# Reasonance

A collaborative AI reasoning platform built with [Reflex](https://reflex.dev) that facilitates dialogue between Claude (Anthropic) and GPT (OpenAI). The application enables two LLMs to independently respond to prompts, critique each other's outputs, and iteratively converge on shared conclusions through multiple rounds of discussion.

## Features

- **Dual LLM Conversation**: Claude and GPT respond independently and critique each other
- **Two Conversation Modes**:
  - **Convergence Mode**: Both LLMs provide responses, critique each other, and work toward agreement
  - **Peer Review Mode**: Claude provides a response, GPT reviews it, Claude revises, and GPT re-reviews
- **Automatic Convergence Detection**: Detects when both LLMs agree on conclusions
- **Extended Thinking Support**: Claude extended thinking with configurable token budget
- **Customizable System Prompts**: Configure prompts for each LLM and mode
- **Real-time Updates**: WebSocket-based UI with live status updates
- **Export Functionality**: Download conversations as markdown

## Prerequisites

- Python 3.12+
- Anthropic API key
- OpenAI API key

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/jivishov/reasonance.git
   cd reasonance
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # or
   venv\Scripts\activate     # Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API keys**:
   ```bash
   echo "ANTHROPIC_API_KEY=your-anthropic-key" >> .env
   echo "OPENAI_API_KEY=your-openai-key" >> .env
   ```

5. **Initialize Reflex**:
   ```bash
   reflex init
   ```

## Usage

Development mode:

```bash
reflex run
```

The application will be available at:

- Frontend: http://localhost:3000
- Backend: http://localhost:8000

## Docker Deployment

Build and run with Docker:

```bash
docker build -t reasonance .
docker run -p 3000:3000 \
  -e ANTHROPIC_API_KEY=your-anthropic-key \
  -e OPENAI_API_KEY=your-openai-key \
  reasonance
```

The application will be available at http://localhost:3000.

## Fly.io Deployment

This repository includes a `fly.toml` configuration file for deployment to [Fly.io](https://fly.io).

```bash
fly auth login
fly secrets set ANTHROPIC_API_KEY=your-anthropic-key
fly secrets set OPENAI_API_KEY=your-openai-key
fly deploy
```

## Project Structure

```text
reasonance/
+-- llm_convergence/           # Main application
|   +-- llm_convergence.py     # UI entry point
|   +-- flow_page.py           # React Flow UI
|   +-- flow_state.py          # React Flow state management
|   +-- state.py               # Classic state management
|   +-- domain/                # Data models and enums
|   +-- services/              # LLM services and orchestration
|   +-- components/            # UI components
|   +-- storage/               # Session storage
+-- deploy/                    # Production server runner
+-- requirements.txt           # Python dependencies
+-- rxconfig.py                # Reflex configuration
+-- Dockerfile                 # Container definition
+-- fly.toml                   # Fly.io deployment config
```

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `ANTHROPIC_API_KEY` | Anthropic API key for Claude | Yes |
| `OPENAI_API_KEY` | OpenAI API key for GPT | Yes |
| `REFLEX_ENV` | Set to `prod` for production | No |
| `PORT` | Production container port, default `3000` | No |
| `REFLEX_HOST` | Production bind host, default `0.0.0.0` | No |

## License

MIT License - see [LICENSE](LICENSE) for details.
