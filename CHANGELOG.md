# Changelog

## December 2026

**If you built a Docker image from this repository or from the book with your `.env` file in the folder, and shared or pushed that image, replace your keys now.** The image contains the file, and anyone who can pull the image can read it. Replace every key you kept in that file, usually OpenRouter and LangSmith: delete the old key on the provider's website and create a new one. The key pages are https://openrouter.ai/keys and https://smith.langchain.com/settings. Deleting the image is not enough. Images built from `main` no longer contain `.env`: the Dockerfile's last lines show how to pass it when you start the container. Use that command, because the one in the book passes no keys.

The files printed in Chapter 13 of older copies of the book still copy `.env`. Before you build from them, add the lines `**/.env` and `**/.env.*` to `.dockerignore`. The `ch13` and `ch14` tags have the corrected files since December 24, 2026. If you downloaded the code earlier, run `git fetch --tags --force` before you use a tag.

Below, "the new code" means the `main` branch.

| What was wrong | Who is affected | What to do |
|---|---|---|
| Three of the five models are no longer on OpenRouter's list | Everyone | Use the new code. All names are now in `model_config.py` |
| The agent never received its system prompt, so it ran without its security rules | Everyone who uses the RAG agent, the later scripts or the web app | Use the new code. If you typed the code from the book, copy `agent_graph_factory.py` and the `create_graph_app(...)` lines |
| The index could not be built, because the `source_code/` folder was missing | Everyone who cloned `main` | Follow the new step 5 in the README |
| An agent could call the model in a loop almost without end | Everyone on a current LangGraph | Use the new code, which stops after 25 steps |
| A tool that failed stopped the whole agent | Same | Use the new code |
| The security tests could pass an agent that obeyed the attack | Users of `07_secure_agent_tests.py` | Run the tests again with the new code |
| The web app forgot the conversation, and showed nothing when a call failed | Users of `app.py` | Use the new code |
| The web app had no sign-in | Anyone who deployed it | Use the new code, then set `APP_PASSWORD` (see the README) and a credit limit on your key |
| The package list printed in Chapter 8 can no longer be installed | Anyone who typed it from the book | Use `requirements.txt` from `main` |
| A missing key gave an error about OpenAI | Everyone | Scripts now name `OPENROUTER_API_KEY` |
| On Windows, building the index could stop with a `UnicodeDecodeError` | Windows users who cloned `main` | Use the new `create_vectorstore.py`, then run it again |
| If a model call failed in `06_resilient_agent.py`, the index stayed in its backup folder | Users of that script | Run `python create_vectorstore.py` again |

Also new: tested, pinned package versions without four unused packages, and `check_models.py`, which tells you when a model is being retired.

Of the chapter tags, only `ch13` and `ch14` have changed: their Docker images no longer contain your `.env` file or the Git history.
