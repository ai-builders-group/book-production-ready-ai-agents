# file: 03_run_evaluation.py

import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langsmith import Client
from langsmith.evaluation import evaluate

from agent_graph_factory import create_graph_app
from model_config import COMPARISON_MODEL, MODEL, require_api_key
from tools.word_counter import count_words

OPENROUTER_API_URL = "https://openrouter.ai/api/v1"


def main():
    """Main function to run A/B test evaluations on our agent."""
    load_dotenv()
    require_api_key()
    client = Client()

    # 1. Define the models and dataset for our A/B test
    models_to_test = [MODEL, COMPARISON_MODEL]
    dataset_name = "word-count-golden-set"

    print(f"--- Running Evaluations on Dataset: '{dataset_name}' ---")

    # 2. Loop through each model to be tested
    for model_name in models_to_test:
        print(f"\n--- Testing Model: {model_name} ---")

        llm = ChatOpenAI(
            model=model_name,
            temperature=0,
            openai_api_key=os.getenv("OPENROUTER_API_KEY"),
            openai_api_base=OPENROUTER_API_URL,
        )

        # Create a new agent instance for this specific model using our factory
        app = create_graph_app(llm, tools=[count_words])

        project_name = f"test-{model_name.replace('/', '-').replace(':', '_')}"

        # 3. Call the modern 'evaluate' function from the langsmith SDK
        # This function handles fetching the dataset, running our agent (`app.invoke`)
        # for each example, and logging everything to a new experiment.
        evaluate(
            app.invoke,
            data=dataset_name,
            experiment_prefix=project_name,
            description=f"A/B test run for model: {model_name}",
            client=client,
        )

        print(f"--- Test complete. Results in project: '{project_name}' ---")


if __name__ == "__main__":
    main()
