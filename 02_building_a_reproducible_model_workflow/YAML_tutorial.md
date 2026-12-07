# YAML Tutorial
YAML is a cross-language data format to store data structures in a human-readable way. It is similar to JSON, but it has fewer boilerplate characters and it is easier to read. YAML has many features (including references, multi-document files, and other advanced features). 

In YAML, just like in Python, the document structure is an integral part of the definition of the data structures.Therefore, spaces are important and indentation is used to open and close data structures. Note that tabs are not allowed in YAML documents, only spaces are.

## 1. Lists
Python:
```python
my_list = ['a word', 'b', 1, 3.5]
```
YAML:
```yaml
- "a word"
- b
- 1
- 3.5
```

**Nested list**

Python:
```python
my_list = ['a word', [1, 2, 'a'], 1, 3.5]
```
YAML:
```yaml
- a word
- - 1
    - 2
    - a
- 1
- 3.5
```
## 2. Dictionary
Python:
```python
d = {'key_1': 1, 'key_2': "a string", 'another_key': 2.5}
```
YAML:
```yaml
key_1: 1
key_2: a string
another_key: 2.5
```

**Nested dictionary**

Python:
```python
d = {
  "a": "a value",
  "b": {
    "c": 1.2,
    "d": 1,
    "e": "a string"
  },
  "c": 5
}
```
YAML:
```yaml
a: a value
b:
  c: 1.2
  d: 1
  e: a string
c: 5
```
Note that the quotes are optional in YAML, although they are usually a good idea if you are using characters beyond letters, numbers, and spaces

## 3. Mixing dictionaries and lists
Python:
```python
d = {
  "a": "a value",
  "b": {
    "c": 1.2,
    "d": 1,
    "e": "a string"
  },
  "c": [1, 2, "another string"]
}
```
YAML:
```yaml
a: a value
b:
  c: 1.2
  d: 1
  e: a string
c:
  - 1
  - 2
  - another string
```

## conda.yml
YAML:
```yaml
name: download_data
channels:
  - conda-forge
  - defaults
dependencies:
  - requests=2.24.0
  - pip=20.3.3
  - pip:
        - wandb==0.10.21
```

Python code to transform it:
```python
import yaml

with open("conda.yml") as fp:
    d = yaml.safe_load(fp)

print(d)
```
```python
{
    "name": "download_data",
    "channels": [
        "conda-forge",
        "defaults"
    ],
    "dependencies": [
        "requests=2.24.0",
        "pip=20.3.3",
        {
            "pip": [
                "wandb==0.10.21"
            ]
        }
    ]
}
```

## MLProject
```yaml
name: download_data
conda_env: conda.yml

entry_points:
  main:
    parameters:
      file_url:
        description: URL of the file to download
        type: uri
      artifact_name:
        description: Name for the W&B artifact that will be created
        type: str
      artifact_type:
        description: Type of the artifact to create
        type: str
        default: raw_data
      artifact_description:
        description: Description for the artifact
        type: str

    command: >-
      python download_data.py --file_url {file_url} \
                              --artifact_name {artifact_name} \
                              --artifact_type {artifact_type} \
                              --artifact_description {artifact_description}
```

Python code to transform it:
```python
import yaml
with open("MLproject") as fp:
  d = yaml.safe_load(fp)
print(d)
```
```python
{
    "name": "download_data",
    "conda_env": "conda.yml",
    "entry_points": {
        "main": {
            "parameters": {
                "file_url": {
                    "description": "URL of the file to download",
                    "type": "uri"
                },
                "artifact_name": {
                    "description": "Name for the W&B artifact that will be created",
                    "type": "str"
                },
                "artifact_type": {
                    "description": "Type of the artifact to create",
                    "type": "str",
                    "default": "raw_data"
                },
                "artifact_description": {
                    "description": "Description for the artifact",
                    "type": "str"
                }
            },
            "command": "python download_data.py --file_url {file_url} 
                                                --artifact_name {artifact_name}
                                                --artifact_type {artifact_type} 
                                                --artifact_description {artifact_description}"
        }
    }
}
```