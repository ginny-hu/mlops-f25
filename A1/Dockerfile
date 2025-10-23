#FROM ubuntu:latest
#LABEL authors="ginnyhu"
#
#ENTRYPOINT ["top", "-b"]
FROM python:3.13

WORKDIR /code

COPY requirements.txt /code/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

COPY model_params.pkl /code/model_params.pkl

COPY ./app /code/app

CMD ["fastapi", "run", "app/main.py", "--port", "80"]