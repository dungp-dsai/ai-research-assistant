from langchain.messages import AIMessage
from langchain_core.output_parsers import StrOutputParser
from pydantic import BaseModel, ConfigDict, Field, ValidationError

class StudyFinding(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    sample_size: int | None = Field(gt=0)
    evidence: str = Field(min_length=1, pattern=r"\S")

def parse_finding(message: AIMessage) -> StudyFinding:
    text = StrOutputParser().invoke(message)
    return StudyFinding.model_validate_json(text)

def main():
    replies = [
        AIMessage(content='{"sample_size": 24, "evidence": "The study enrolled 24 volunteers."}'),
        AIMessage(content='{"sample_size": "24", "evidence": "Volunteers completed a survey."}'),
        AIMessage(content='{"sample_size": 12'),
        AIMessage(content='{"sample_size": null, "evidence": "Volunteers completed a survey."}'),
    ]

    for reply in replies:
        try:
            finding = parse_finding(reply)
        except ValidationError as error:
            issue = error.errors()[0]
            field = ".".join(str(part) for part in issue["loc"]) or "reply"
            print(f"Rejected {field} ({issue['type']}).")
        else:
            count = finding.sample_size
            print(f"Sample size: {count if count is not None else 'Not stated'}")
            print(f"Evidence: {finding.evidence}")


if __name__ == '__main__':
    main()