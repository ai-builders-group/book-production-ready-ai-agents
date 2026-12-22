# Step 1: Start from a secure, minimal Python base image
FROM python:3.11-slim

# Step 2: Set the working directory. This will be the context for all subsequent commands.
WORKDIR /app

# Step 3: Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Step 4: Copy the rest of the application source code and configuration
COPY . .

# Step 5: Build the data artifact (the vectorstore) inside the container
RUN python create_vectorstore.py

# Step 6: Expose the port that Chainlit runs on
EXPOSE 8000

# Step 7: Define the command to run when the container starts
# Keys are not in the image. Pass them at run time: docker run -p 8000:8000 -v "$PWD/.env:/app/.env:ro" <image>
CMD ["chainlit", "run", "app.py", "--host", "0.0.0.0", "--port", "8000"]
