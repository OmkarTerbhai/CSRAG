from typesafe_sdk import TypeSafeClient;
from typesafe_sdk import Noul;

# Create a reusable, zero-argument callable that executes the TypeSafe client
# using the supplied prompt and question configuration.
def get_typesafe_client(prompt: str, api_key: str, base_url: str,
                        model: str, questions: dict[str, Noul] ) :

    def call_client() :
        with TypeSafeClient(
                api_key=api_key,
                base_url=base_url,
                model=model
        ) as client:
            response = client.system_one(
                state={"message": prompt},
                questions=questions
            )

            return response;

    return call_client;