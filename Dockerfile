# TODO: This container image should be based on the official Python 3.12 (tag "3.12-bookworm") image.
# Use the FROM instruction to specify the base image.
# See https://docs.docker.com/reference/dockerfile/#from and https://hub.docker.com/_/python.
# Replace this line with: FROM python:3.12-bookworm
...

# TODO: Add at least two best practices labels: maintainer and version.
# Labels provide metadata about the image. Add your email as maintainer and version "1.0".
# Use the LABEL instruction. See https://docs.docker.com/reference/dockerfile/#label.
# Example format: LABEL key="value"
...

# TODO: Set the working directory to /app.
# This creates the directory and makes it the current working directory for subsequent instructions.
# Use the WORKDIR instruction. See https://docs.docker.com/reference/dockerfile/#workdir.
...

# Copy the "dependency list" (requirements.txt) and install them using "pip install -r requirements.txt", issued via RUN instruction. See https://docs.docker.com/reference/dockerfile/#copy and https://docs.docker.com/reference/dockerfile/#run.
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy the relevant files into the container image. See https://docs.docker.com/reference/dockerfile/#copy.
COPY . .

# Create a service user ("svcuser") and permit it on /app. Switch to the user. See https://docs.docker.com/reference/dockerfile/#run and https://docs.docker.com/reference/dockerfile/#user.
RUN useradd -r -u 1001 svcuser && \
  chown -R svcuser:svcuser /app
USER svcuser:svcuser

# TODO: Expose port 8000/tcp by default.
# This documents which port the application uses (must match the port in CMD below).
# Use the EXPOSE instruction. See https://docs.docker.com/reference/dockerfile/#expose.
...

# Start the Python-based ASGI web server, uvicorn, listening on all network interfaces on port 8000/tcp. See https://docs.docker.com/reference/dockerfile/#cmd.
CMD ["uvicorn", "main:app", "--host=0.0.0.0", "--port=8000"]