**Standard prediction**
```bash
curl -X POST http://localhost:8000/predict \
    -H "Content-Type: application/json" \
    -d '{"text": "I am so happy today!"}'
```
**Token-level explanation for all labels**
```bash
curl -X POST http://localhost:8000/explain \
    -H "Content-Type: application/json" \
    -d '{"text": "I am so happy today!"}'
```
**Combined prediction and explanation for the top label**
```bash
curl -X POST http://localhost:8000/predict-explain \
    -H "Content-Type: application/json" \
    -d '{"text": "I am so happy today!"}'
```