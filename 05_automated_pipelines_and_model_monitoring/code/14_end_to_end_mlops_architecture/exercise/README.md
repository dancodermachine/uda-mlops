```bash
export AWS_PROFILE=developer
poetry run python pipeline.py --role "$AWS_SAGEMAKER_ROLE"
AWS_ARN_MODEL_DEPLOYED
```

```bash
export AWS_PROFILE=developer

# look up the model.tar.gz behind your registered model package
export MODEL_S3=$(poetry run python -c "
import boto3, os
p = boto3.client('sagemaker').describe_model_package(ModelPackageName=os.environ['AWS_ARN_MODEL_DEPLOYED'])
print(p['InferenceSpecification']['Containers'][0]['ModelDataUrl'])
")
echo $MODEL_S3

# deploy
poetry run python deploy.py --model-s3 "$MODEL_S3" --role "$AWS_SAGEMAKER_ROLE"
```