# Deployment

## Termux upgrade

Keep your existing model and database. Stop the previous UI with Ctrl+C. In the existing Git clone, extract the v5 ZIP, run `bash scripts/check.sh`, and start:

```sh
python main.py --start --model "$HOME/projects/jarvis-ai-pro/models/qwen.gguf" --threads 6
```

Open http://127.0.0.1:8090. If an existing llama-server runs on port 8080, its settings are reused. Do not run two UI instances on port 8090.

## GitHub release and Pages

After checking the app, run `bash scripts/publish.sh /path/to/JARVIS-AI-PRO-v5.0-GitHub.zip`. This publishes the source release to the existing `jarvis-ai-pro` repository. It does not force-push or add local data. Pages is a separate opt-in operation. From the repository:

```sh
# If Pages is not yet enabled (GitHub Actions as source):
gh api --method POST repos/{owner}/{repo}/pages -f build_type=workflow
# If Pages already exists but uses branch publishing, switch its source:
# gh api --method PUT repos/{owner}/{repo}/pages -f build_type=workflow
gh workflow run pages.yml --ref main
gh run list --workflow pages.yml --limit 1
```

If the first request says Pages already exists, inspect with `gh api repos/{owner}/{repo}/pages`. Verify the workflow result and use its deployment URL. The expected URL for the original repository is `https://ula24-03.github.io/jarvis-ai-pro/`. Pages hosts documentation and a scripted demo only, not the AI service. Organization rules and repository permissions may restrict Pages.

## Linux Docker (optional)

Use a Docker host running a local llama.cpp inference server at 127.0.0.1:8080. Build and start the workspace as a non-root container user:

```sh
docker build -t jarvis-ai-pro:5.0.0 .
docker volume create jarvis-memory
docker run --rm --name jarvis --network host -v jarvis-memory:/app/memory jarvis-ai-pro:5.0.0
```

This is intended for native Linux Docker host networking; it is not an Android/Termux installation method and is not a portable Docker Desktop setup. The inference model and llama.cpp are not bundled. No public port mapping is used. The local workspace binds to loopback. Docker build/runtime still require verification on a Docker host. Do not expose the app to public networks.
