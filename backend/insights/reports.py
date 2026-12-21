from applications.models import StageRecord

from .gms import AIServiceError, generate_json
from .validation import object_with_fields, texts


REPORT_INSTRUCTION = """당신은 취업 준비 기록을 바탕으로 다음 행동의 우선순위를 정합니다.
metrics에 제공된 관측 수치와 available_actions만 사용하세요. 합격이나 불합격의 원인을 추정하지 마세요.
확정 결과 수가 0이면 해당 단계 합격률은 알 수 없습니다. 표본이 작으면 결과를 일반화하지 마세요.
임박한 마감이 있으면 제출 점검을 우선 고려하세요.
JSON 객체 하나로 답하세요. priority_keys 배열에 available_actions의 서로 다른 키 3개를 우선순위 순서대로 넣으세요.
다른 키나 설명문을 넣지 마세요."""


def report_metrics(dashboard):
    return {
        "totals": dashboard["totals"],
        "stage_rates": dashboard["stage_rates"],
        "role_count": len(dashboard["role_counts"]),
        "skill_count": len(dashboard["skills"]),
        "experience_count": len(dashboard["experience_usage"]),
        "upcoming_count": len(dashboard["upcoming"]),
    }


def recommend_priorities(metrics):
    decided = sum(stage["decided"] for stage in metrics["stage_rates"].values())
    actions = {
        "record_results": {
            "title": "전형 결과 기록 점검",
            "action": "지원 이력에서 완료한 전형의 결과와 다음 일정을 정리해 보세요.",
            "evidence": f"합격 또는 불합격을 기록한 전형 {decided}건",
        },
        "review_roles": {
            "title": "지원 직무별 요구 역량 정리",
            "action": "살펴보고 있는 직무의 공고에서 자주 요구하는 역량을 경험과 연결해 보세요.",
            "evidence": f"기록된 지원 직무 {metrics['role_count']}종",
        },
        "prepare_essays": {
            "title": "자소서에 연결할 경험 점검",
            "action": "문항마다 내 역할과 행동, 결과를 설명할 수 있는 경험을 골라 보세요.",
            "evidence": f"자소서 문항에 연결한 고유 경험 {metrics['experience_count']}건",
        },
        "organize_skills": {
            "title": "경험과 역량 정리",
            "action": "경험의 상황, 과제, 행동과 결과를 정리하고 설명할 수 있는 역량을 붙여 보세요.",
            "evidence": f"경험의 STAR 분석에 기록된 고유 역량 {metrics['skill_count']}종",
        },
    }
    if metrics["upcoming_count"]:
        actions["check_deadlines"] = {
            "title": "가까운 마감부터 제출 점검",
            "action": "가까운 마감 순으로 지원 서류와 제출 상태를 확인해 보세요.",
            "evidence": f"7일 이내 마감 예정 지원 {metrics['upcoming_count']}건",
        }
    stage_actions = {
        StageRecord.Stage.DOCUMENT: "지원 직무의 요구 사항에 맞춰 자소서의 근거 사례를 다시 읽어 보세요.",
        StageRecord.Stage.WRITTEN: "기록한 필기 유형을 확인하고 익숙하지 않은 유형의 문제를 연습해 보세요.",
        StageRecord.Stage.INTERVIEW: "면접 답변의 근거가 되는 경험과 이어질 질문을 연습해 보세요.",
        StageRecord.Stage.FINAL: "최종 전형에서 설명할 지원 동기와 기여할 수 있는 역할을 정리해 보세요.",
    }
    for stage in StageRecord.Stage:
        result = metrics["stage_rates"][stage.value]
        if result["decided"]:
            actions[stage.value] = {
                "title": f"{stage.label} 전형 준비 점검",
                "action": stage_actions[stage],
                "evidence": f"{stage.label} 결과 확정 {result['decided']}건 중 합격 {result['passed']}건",
            }

    result = generate_json(REPORT_INSTRUCTION, {
        "metrics": metrics,
        "available_actions": {key: item["title"] for key, item in actions.items()},
    })
    object_with_fields(result, ("priority_keys",))
    chosen = texts(result["priority_keys"], maximum=3, item_length=50)
    if len(set(chosen)) != 3 or any(key not in actions for key in chosen):
        raise AIServiceError()
    return [actions[key] for key in chosen]
