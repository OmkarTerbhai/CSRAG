from app.config.settings import Settings;
from app.util.decision_client import get_typesafe_client;
from typesafe_sdk import Noul;

class DecisionGateway :
    def __init__(
            self,
            model: str,
            api_key: str,
            base_url: str,
            questions: dict[str, Noul],
            prompt: str):

        self._client = get_typesafe_client(prompt, api_key, base_url, model, questions);


    def call_decision_model(self, noul_key: str):
        typesafe_res = self._client();
        res = typesafe_res.nouls[noul_key];
        is_document_relevant = res.noul;
        confidence = round(is_document_relevant, 2);

        return confidence;

    @classmethod
    def from_settings(cls, questions: dict[str, Noul], prompt: str, settings: Settings) -> "DecisionGateway" :
        return cls(
            settings.decision_model,
            settings.openrouter_api_key,
            settings.base_url,
            questions,
            prompt
        )