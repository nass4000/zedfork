# Zed AI API Documentation

This document outlines the key aspects of the Zed AI API, including the API endpoint, authentication mechanism, and request format.

## API Endpoint

The base URL for the Zed AI API is:

`https://cloud.zed.dev`

## Authentication

All requests to the Zed AI API must be authenticated using a bearer token. The token is obtained by calling the `create_llm_token` method on the `cloud_client` and is sent in the `Authorization` header of each request:

`Authorization: Bearer <token>`

## Request Format

All API requests are `POST` requests with a JSON body and the `Content-Type` header set to `application/json`.

### Endpoints

- `/models`: Lists the available language models.
- `/completions`: Submits a prompt for completion.
- `/count_tokens`: Counts the number of tokens in a given prompt.

### Request Body Structures

#### `/completions`

```json
{
  "thread_id": "optional_string",
  "prompt_id": "optional_string",
  "intent": "optional_string",
  "mode": "optional_string",
  "provider": "string",
  "model": "string",
  "provider_request": {
    // Provider-specific request object
  }
}
```

#### `/count_tokens`

```json
{
  "provider": "string",
  "model": "string",
  "provider_request": {
    // Provider-specific request object
  }
}
```
