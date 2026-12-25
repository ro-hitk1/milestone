
from ai.groq_client import get_groq_client
from ai.prompt_templates import get_system_prompt, build_fitness_prompt
from ai.response_validator import validate_response


def test_question(client, question):
    print("\n" + "=" * 65)
    print("QUESTION:", question)

    user_prompt = build_fitness_prompt(question)

    try:
        response = client.generate(
            system_prompt=get_system_prompt(),
            user_prompt=user_prompt,
            temperature=0.3,
            max_tokens=700,
        )

        validation = validate_response(response)

        print("\nAI RESPONSE:")
        print(response)

        print("\nVALIDATION:", validation.is_valid)

        if validation.issues:
            print("ISSUES:", validation.issues)

        return response, validation.is_valid

    except Exception as error:
        print("\nERROR:", type(error).__name__, str(error))
        return None, False


def main():
    print("MILESTONE - AI FITNESS COACH ASSISTANT")
    print("LIVE GROQ INTEGRATION TEST")

    try:
        client = get_groq_client()
    except Exception as error:
        print("CLIENT INITIALIZATION FAILED:", error)
        return

    questions = [
        "I am a beginner. How can I improve my stamina?",
        "Suggest a balanced Indian vegetarian diet for someone who exercises.",
        "How many days per week should a beginner do strength training?",
        "What is the best way to lose weight without crash dieting?",
        "What is the capital of France?",
    ]

    results = []

    for question in questions:
        response, valid = test_question(client, question)
        results.append((question, response is not None, valid))

    print("\n" + "=" * 65)
    print("TEST SUMMARY")

    for question, received, valid in results:
        print(
            f"{'PASS' if received else 'FAIL'} | "
            f"{'VALID' if valid else 'REVIEW'} | {question}"
        )


if __name__ == "__main__":
    main()
