Run:
```bash
poetry run python upload_artifact.py --input_file zen.txt \
              --artifact_name zen_of_python \
              --artifact_type text_file \
              --artifact_description "20 aphorisms about writing good python code"
```
```bash
poetry run python use_artifact.py --artifact_name exercise_1/zen_of_python:v0
```