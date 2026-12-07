## Build the Docker image

Run this from the `demo/` folder (where the `Dockerfile` is):

```bash
docker build -t ner-api .
```

| Part | Meaning |
|---|---|
| `docker build` | Create an **image**: a packaged snapshot with Python, the packages and the code, ready to run anywhere |
| `-t ner-api` | **Tag** (name) for the image, used later in `docker run ner-api`. Without a version it becomes `ner-api:latest` |
| `.` | **Build context**: the folder Docker reads files from (the current folder). It uses the `Dockerfile` here, and `COPY` takes files from here. Don't forget the dot! |

Docker runs the `Dockerfile` from top to bottom: it downloads the
`python:3.12-slim` base image (first time only), installs `requirements.txt`
(the slow part) and copies `main.py`.

Check that the image exists:

```bash
docker images
```

## Run the container

```bash
docker run -p 8001:8000 ner-api
```

| Part | Meaning |
|---|---|
| `docker run` | Start a **container** (a running copy of the image) |
| `-p 8001:8000` | **Port mapping** `codespace port : container port`. The API listens on port 8000 *inside* the container; this makes it reachable on port **8001** of the codespace. Use any free port on the left (e.g. if 8000 is already taken) |
| `ner-api` | The image to run (the name given with `-t` when building) |

On startup the container downloads the NER model from Hugging Face (it isn't
stored in the image), so wait until uvicorn prints
`Uvicorn running on http://0.0.0.0:8000`. That address is *inside* the
container; from the codespace use port **8001**.

Test it from another terminal:

```bash
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Apple is headquartered in Cupertino."}'
```

Press `Ctrl+C` in the container's terminal to stop it.

## Clean up (free disk space)

Images and build leftovers stay on the codespace disk until you delete them.

```bash
docker ps                          # list running containers
docker stop <CONTAINER_ID>         # stop it (or Ctrl+C in its terminal)
docker rm $(docker ps -aq --filter ancestor=ner-api)   # delete stopped ner-api containers
docker rmi ner-api                 # delete the image
docker builder prune -f            # delete the build cache
docker system df                   # check how much space Docker still uses
```

| Command | What it does |
|---|---|
| `docker stop` | Stops a running container. An image can't be deleted while a container uses it |
| `docker rm ...` | Deletes the stopped containers made from `ner-api` (they keep a link to the image) |
| `docker rmi ner-api` | Deletes the image itself (the biggest part) |
| `docker builder prune -f` | Deletes cached build steps, e.g. downloaded packages (`-f` = don't ask to confirm) |

To rebuild later, just run `docker build -t ner-api .` again.

> **CPU only:** the first line of `requirements.txt`
> (`--extra-index-url https://download.pytorch.org/whl/cpu`) makes pip install
> the CPU-only build of `torch`. It's a fraction of the size of the GPU build
> (which is several GB and can fill the codespace disk), and the codespace has
> no GPU anyway.
