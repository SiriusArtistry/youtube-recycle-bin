# syntax=docker/dockerfile:1
FROM python:3.13.9
# Sets the working directory to `/code`
WORKDIR /
# Copies `requirements.txt`
COPY requirements.txt .
# Installs the Python dependencies
RUN pip install -r requirements.txt
# Copies the current directory `.` in the project to the workdir `.` in the image
COPY . .
# Exposes Port
EXPOSE 8080
# # Sets the default command for the container
CMD ["python", "gui.py"]