"""State management for the React Flow based LLM convergence page."""
import reflex as rx
from typing import List, Dict, Any, Optional
import asyncio
import time
import logging
import uuid
import copy

from .domain.models import Conversation, Round, Response
from .domain.enums import ConvergenceStatus, ConversationMode, LLMProvider
from .services.anthropic_service import AnthropicService
from .services.openai_service import OpenAIService
from .services.convergence import ConvergenceDetector
from .storage.session_storage import SessionStorage

logger = logging.getLogger(__name__)
STREAM_UPDATE_INTERVAL_SEC = 0.1


# Node type constants
NODE_PROMPT = "prompt"
NODE_CLAUDE = "claude"
NODE_GPT = "gpt"
NODE_CONVERGENCE = "convergence"


def create_node(
    node_id: str,
    node_type: str,
    label: str,
    position: Dict[str, float],
    data: Optional[Dict[str, Any]] = None,
    style: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Create a node dictionary for React Flow with custom rendering."""
    # Parse header from label (first line)
    lines = label.split('\n')
    header = lines[0] if lines else ""

    node = {
        "id": node_id,
        "type": "custom",  # Use custom node type for markdown + copy button
        "position": position,
        "draggable": True,
        "data": {
            "label": label,
            "header": header,
            "nodeType": node_type,
            "style": style or {},  # Pass style to custom node via data
            **(data or {})
        },
    }
    return node


def create_edge(
    source: str,
    target: str,
    edge_id: Optional[str] = None,
    label: Optional[str] = None,
    animated: bool = False,
    style: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Create an edge dictionary for React Flow."""
    edge = {
        "id": edge_id or f"{source}-{target}",
        "source": source,
        "target": target,
    }
    if label:
        edge["label"] = label
    if animated:
        edge["animated"] = animated
    if style:
        edge["style"] = style
    return edge


# Node styles for different types - larger nodes to show more content
NODE_STYLES = {
    NODE_PROMPT: {
        "background": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
        "color": "white",
        "border": "2px solid #5a67d8",
        "borderRadius": "12px",
        "padding": "15px",
        "height": "210px",
        "maxHeight": "210px",
        "minHeight": "210px",
        "overflow": "hidden",
        "minWidth": "320px",
        "maxWidth": "440px",
        "textAlign": "center",
        "fontWeight": "bold",
        "fontSize": "13px",
        "lineHeight": "1.4",
        "whiteSpace": "pre-wrap",
        "wordWrap": "break-word",
    },
    NODE_CLAUDE: {
        "background": "linear-gradient(135deg, #f97316 0%, #ea580c 100%)",
        "color": "white",
        "border": "2px solid #c2410c",
        "borderRadius": "12px",
        "padding": "15px",
        "height": "210px",
        "maxHeight": "210px",
        "minHeight": "210px",
        "overflow": "hidden",
        "minWidth": "320px",
        "maxWidth": "440px",
        "fontSize": "12px",
        "lineHeight": "1.5",
        "whiteSpace": "pre-wrap",
        "wordWrap": "break-word",
        "textAlign": "left",
    },
    NODE_GPT: {
        "background": "linear-gradient(135deg, #10b981 0%, #059669 100%)",
        "color": "white",
        "border": "2px solid #047857",
        "borderRadius": "12px",
        "padding": "15px",
        "height": "210px",
        "maxHeight": "210px",
        "minHeight": "210px",
        "overflow": "hidden",
        "minWidth": "320px",
        "maxWidth": "440px",
        "fontSize": "12px",
        "lineHeight": "1.5",
        "whiteSpace": "pre-wrap",
        "wordWrap": "break-word",
        "textAlign": "left",
    },
    NODE_CONVERGENCE: {
        "background": "linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%)",
        "color": "#1f2937",
        "border": "2px solid #d97706",
        "borderRadius": "50%",
        "padding": "20px",
        "minWidth": "120px",
        "minHeight": "120px",
        "display": "flex",
        "alignItems": "center",
        "justifyContent": "center",
        "fontWeight": "bold",
    },
}


class FlowState(rx.State):
    """State for the React Flow based LLM convergence visualization."""

    # React Flow nodes and edges
    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []

    # Store user-dragged node positions to preserve them across rebuilds
    node_positions: Dict[str, Dict[str, float]] = {}
    is_dragging: bool = False

    # Selected node for viewing content
    selected_node_id: str = ""
    selected_node_content: str = ""
    selected_node_type: str = ""

    # Conversation state (same as AppState)
    user_prompt: str = ""
    conversation_data: Dict[str, Any] = {}
    is_loading: bool = False
    error_message: str = ""
    loading_status: str = ""

    # Settings
    auto_convergence: bool = True
    max_rounds: int = 10
    conversation_mode: str = "convergence"

    # Model settings
    openai_model: str = "gpt-5.2"
    openai_effort: str = "medium"
    gpt_pro_confirmed: bool = False
    anthropic_model: str = "claude-sonnet-4-5"
    anthropic_thinking_enabled: bool = True
    anthropic_thinking_budget: int = 16000

    # API Keys
    api_keys_text: str = "OPENAI_API_KEY=\nANTHROPIC_API_KEY="

    # Settings dialog
    settings_dialog_open: bool = False

    # Content dialog
    content_dialog_open: bool = False

    # Prompts (same as AppState)
    conv_claude_system: str = (
        "You are participating in a collaborative reasoning exercise. "
        "Another AI will also respond to this prompt independently. "
        "After initial responses, you will critique each other's outputs "
        "until you converge on a shared conclusion."
    )
    conv_gpt_system: str = (
        "You are participating in a collaborative reasoning exercise. "
        "Another AI will also respond to this prompt independently. "
        "After initial responses, you will critique each other's outputs "
        "until you converge on a shared conclusion."
    )
    conv_claude_critique_system: str = "You are continuing a collaborative reasoning exercise."
    conv_claude_critique_instruction: str = (
        "Critique the other AI's response. Identify agreements, disagreements, "
        "and suggest refinements. If you believe you have converged on a shared "
        "conclusion, explicitly state: 'CONVERGENCE DECLARED' at the end of your response."
    )
    conv_gpt_critique_system: str = "You are continuing a collaborative reasoning exercise."
    conv_gpt_critique_instruction: str = (
        "Critique the other AI's response. Identify agreements, disagreements, "
        "and suggest refinements. If you believe you have converged on a shared "
        "conclusion, explicitly state: 'CONVERGENCE DECLARED' at the end of your response."
    )

    def _create_anthropic_service(self) -> AnthropicService:
        """Create Anthropic service with current settings."""
        return AnthropicService(
            api_key=self.get_anthropic_api_key(),
            model=self.anthropic_model,
            thinking_enabled=self.anthropic_thinking_enabled,
            thinking_budget=self.anthropic_thinking_budget
        )

    def _create_openai_service(self) -> OpenAIService:
        """Create OpenAI service with current settings."""
        return OpenAIService(
            api_key=self.get_openai_api_key(),
            model=self.openai_model,
            effort=self.openai_effort
        )

    def _create_storage(self) -> SessionStorage:
        """Create storage instance."""
        return SessionStorage()

    def _get_api_key_from_settings(self, key_name: str) -> Optional[str]:
        """Parse API key from settings text."""
        if not self.api_keys_text:
            return None
        for line in self.api_keys_text.strip().split('\n'):
            line = line.strip()
            if line.startswith(f"{key_name}="):
                value = line[len(f"{key_name}="):].strip()
                if value:
                    return value
        return None

    def get_openai_api_key(self) -> Optional[str]:
        """Get OpenAI API key - checks env first, then settings."""
        import os
        env_key = os.getenv("OPENAI_API_KEY")
        if env_key:
            return env_key
        return self._get_api_key_from_settings("OPENAI_API_KEY")

    def get_anthropic_api_key(self) -> Optional[str]:
        """Get Anthropic API key - checks env first, then settings."""
        import os
        env_key = os.getenv("ANTHROPIC_API_KEY")
        if env_key:
            return env_key
        return self._get_api_key_from_settings("ANTHROPIC_API_KEY")

    @property
    def conversation(self) -> Optional[Conversation]:
        """Get conversation object from dict."""
        if not self.conversation_data:
            return None
        try:
            return Conversation.from_dict(self.conversation_data)
        except Exception as e:
            logger.error(f"Failed to deserialize conversation: {e}")
            return None

    @rx.var
    def has_conversation(self) -> bool:
        """Check if there is an active conversation."""
        return bool(self.conversation_data and "rounds" in self.conversation_data and len(self.conversation_data["rounds"]) > 0)

    @rx.var
    def current_round_number(self) -> int:
        """Get the current round number."""
        if self.conversation_data and "rounds" in self.conversation_data:
            return len(self.conversation_data["rounds"])
        return 0

    @rx.var
    def status_display(self) -> str:
        """Get human-readable status display."""
        if not self.conversation_data:
            return "No conversation started"
        status_map = {
            "pending": "In Progress",
            "converged": "Converged",
            "diverged": "Diverged",
            "user_decided": "User Decided"
        }
        status = self.conversation_data.get("status", "pending")
        return status_map.get(status, "Unknown")

    @rx.var
    def can_continue(self) -> bool:
        """Check if conversation can continue."""
        if not self.conversation_data or self.is_loading:
            return False
        status = self.conversation_data.get("status", "pending")
        if status == "converged":
            return False
        if self.current_round_number >= self.max_rounds:
            return False
        return True

    @rx.var
    def flow_key(self) -> str:
        """Generate a stable key for React Flow per conversation.

        This avoids remount flicker during streaming while still resetting
        the canvas on a new conversation.
        """
        conv_id = self.conversation_data.get("id") if self.conversation_data else None
        return f"flow-{conv_id}" if conv_id else "flow-empty"

    @rx.var
    def show_effort_selector(self) -> bool:
        """Show effort selector for GPT-5 reasoning models."""
        return self.openai_model.startswith("gpt-5") and self.openai_model != "gpt-5.2-pro"

    @rx.var
    def show_pro_confirmation(self) -> bool:
        """Show confirmation checkbox for gpt-5.2-pro model."""
        return self.openai_model == "gpt-5.2-pro"

    @rx.var
    def can_start_conversation(self) -> bool:
        """Check if conversation can be started based on model settings."""
        if self.is_loading:
            return False
        if not self.user_prompt.strip():
            return False
        if self.openai_model == "gpt-5.2-pro" and not self.gpt_pro_confirmed:
            return False
        return True

    @rx.event
    def set_prompt(self, prompt: str):
        """Set the user prompt."""
        self.user_prompt = prompt

    @rx.event
    def set_api_keys_text(self, value: str):
        """Set the API keys text."""
        self.api_keys_text = value

    @rx.event
    def set_openai_model(self, model: str):
        """Set the OpenAI model."""
        self.openai_model = model
        if model != "gpt-5.2-pro":
            self.gpt_pro_confirmed = False

    @rx.event
    def set_openai_effort(self, effort: str):
        """Set the OpenAI effort level."""
        self.openai_effort = effort

    @rx.event
    def toggle_gpt_pro_confirmation(self):
        """Toggle the GPT Pro confirmation checkbox."""
        self.gpt_pro_confirmed = not self.gpt_pro_confirmed

    @rx.event
    def toggle_anthropic_thinking(self):
        """Toggle Anthropic thinking mode."""
        self.anthropic_thinking_enabled = not self.anthropic_thinking_enabled

    @rx.event
    def toggle_auto_convergence(self):
        """Toggle auto-convergence mode."""
        self.auto_convergence = not self.auto_convergence

    @rx.event
    def set_conversation_mode(self, mode: str):
        """Set the conversation mode."""
        self.conversation_mode = mode

    @rx.event
    def set_anthropic_model(self, model: str):
        """Set the Anthropic model."""
        self.anthropic_model = model

    @rx.event
    def open_settings_dialog(self):
        """Open the settings dialog."""
        self.settings_dialog_open = True

    @rx.event
    def close_settings_dialog(self, open: bool = False):
        """Close the settings dialog."""
        self.settings_dialog_open = False

    @rx.event
    def set_conv_claude_system(self, value: str):
        """Set Claude system prompt."""
        self.conv_claude_system = value

    @rx.event
    def set_conv_gpt_system(self, value: str):
        """Set GPT system prompt."""
        self.conv_gpt_system = value

    @rx.event
    def close_content_dialog(self, open: bool = False):
        """Close the content viewing dialog."""
        self.content_dialog_open = False
        self.selected_node_id = ""
        self.selected_node_content = ""
        self.selected_node_type = ""

    def _get_node_position(self, node_id: str, default_x: float, default_y: float) -> Dict[str, float]:
        """Get node position - use saved position if available, otherwise default."""
        if node_id in self.node_positions:
            return self.node_positions[node_id]
        return {"x": default_x, "y": default_y}

    def _build_flow_from_conversation(self):
        """Build React Flow nodes and edges from conversation data."""
        if not self.conversation_data:
            self.nodes = []
            self.edges = []
            return

        new_nodes = []
        new_edges = []

        # Prompt node at the top - show full prompt
        user_prompt = self.conversation_data.get("user_prompt", "")
        prompt_node = create_node(
            node_id="prompt",
            node_type=NODE_PROMPT,
            label=f"PROMPT\n\n{user_prompt}",
            position=self._get_node_position("prompt", 300, 50),
            data={"content": user_prompt},
            style=NODE_STYLES[NODE_PROMPT]
        )
        new_nodes.append(prompt_node)

        rounds = self.conversation_data.get("rounds", [])
        y_offset = 300
        row_height = 430

        for i, round_data in enumerate(rounds):
            round_num = round_data.get("round_number", i + 1)
            y_pos = y_offset + (i * row_height)

            # Claude response/critique node
            claude_response = round_data.get("claude_response")
            claude_critique = round_data.get("claude_critique")

            if claude_response:
                is_critique = i > 0 and claude_critique
                claude_content = claude_critique.get("content", "") if is_critique and claude_critique else claude_response.get("content", "")
                header = f"CLAUDE R{round_num}" + (" (Critique)" if is_critique else "")
                # Show full content in label
                claude_label = f"{header}\n\n{claude_content}"
                node_id = f"claude_r{round_num}"

                claude_node = create_node(
                    node_id=node_id,
                    node_type=NODE_CLAUDE,
                    label=claude_label,
                    position=self._get_node_position(node_id, 50, y_pos),
                    data={
                        "content": claude_content,
                        "round": round_num,
                        "is_critique": is_critique,
                        "declares_convergence": claude_critique.get("declares_convergence", False) if claude_critique else False
                    },
                    style=NODE_STYLES[NODE_CLAUDE]
                )
                new_nodes.append(claude_node)

                # Edge from prompt or previous round
                if i == 0:
                    new_edges.append(create_edge("prompt", node_id, animated=True))
                else:
                    prev_round = round_num - 1
                    new_edges.append(create_edge(f"gpt_r{prev_round}", node_id, label="critique", animated=True))

            # GPT response/critique node
            openai_response = round_data.get("openai_response")
            openai_critique = round_data.get("openai_critique")

            if openai_response:
                is_critique = i > 0 and openai_critique
                gpt_content = openai_critique.get("content", "") if is_critique and openai_critique else openai_response.get("content", "")
                header = f"GPT R{round_num}" + (" (Critique)" if is_critique else "")
                # Show full content in label
                gpt_label = f"{header}\n\n{gpt_content}"
                node_id = f"gpt_r{round_num}"

                gpt_node = create_node(
                    node_id=node_id,
                    node_type=NODE_GPT,
                    label=gpt_label,
                    position=self._get_node_position(node_id, 600, y_pos),
                    data={
                        "content": gpt_content,
                        "round": round_num,
                        "is_critique": is_critique,
                        "declares_convergence": openai_critique.get("declares_convergence", False) if openai_critique else False
                    },
                    style=NODE_STYLES[NODE_GPT]
                )
                new_nodes.append(gpt_node)

                # Edge from prompt or previous round
                if i == 0:
                    new_edges.append(create_edge("prompt", node_id, animated=True))
                else:
                    prev_round = round_num - 1
                    new_edges.append(create_edge(f"claude_r{prev_round}", node_id, label="critique", animated=True))

        # Add convergence node if converged
        status = self.conversation_data.get("status", "pending")
        if status == "converged" and rounds:
            last_round = len(rounds)
            y_pos = y_offset + (len(rounds) * row_height)

            convergence_node = create_node(
                node_id="convergence",
                node_type=NODE_CONVERGENCE,
                label="CONVERGED",
                position=self._get_node_position("convergence", 350, y_pos),
                style=NODE_STYLES[NODE_CONVERGENCE]
            )
            new_nodes.append(convergence_node)

            # Edges from last round to convergence
            new_edges.append(create_edge(f"claude_r{last_round}", "convergence", style={"stroke": "#fbbf24", "strokeWidth": 3}))
            new_edges.append(create_edge(f"gpt_r{last_round}", "convergence", style={"stroke": "#fbbf24", "strokeWidth": 3}))

        self.nodes = new_nodes
        self.edges = new_edges

    @rx.event
    def handle_node_click(self, node: Dict[str, Any]):
        """Handle node click to show content."""
        node_data = node.get("data", {})
        content = node_data.get("content", "")
        node_type = node_data.get("nodeType", "")

        if content:
            self.selected_node_id = node.get("id", "")
            self.selected_node_content = content
            self.selected_node_type = node_type
            self.content_dialog_open = True

    @rx.event
    def handle_node_drag_start(self, node: Dict[str, Any]):
        """Mark drag in progress to avoid streaming updates during drag."""
        self.is_dragging = True

    @rx.event
    def handle_node_drag_stop(self, node: Dict[str, Any]):
        """Handle node drag stop - save final position to persist across rebuilds."""
        if not node:
            self.is_dragging = False
            return

        node_id = node.get("id")
        position = node.get("position")

        if node_id and position and isinstance(position, dict) and "x" in position and "y" in position:
            # Save the final position for persistence
            new_positions = dict(self.node_positions)
            new_positions[node_id] = {"x": float(position["x"]), "y": float(position["y"])}
            self.node_positions = new_positions
            self._update_node_position(node_id, new_positions[node_id])

        self.is_dragging = False

    def _update_node_position(self, node_id: str, position: Dict[str, float]):
        """Update a node's position in-place without rebuilding all nodes."""
        if not self.nodes:
            return

        new_nodes = []
        for node in self.nodes:
            if node.get("id") == node_id:
                new_node = dict(node)
                new_node["position"] = {"x": float(position["x"]), "y": float(position["y"])}
                new_nodes.append(new_node)
            else:
                new_nodes.append(node)

        self.nodes = new_nodes

    def _update_node_content(self, node_id: str, content: str):
        """Update a node's content without rebuilding all nodes."""
        if not self.nodes:
            return

        new_nodes = []
        for node in self.nodes:
            if node.get("id") == node_id:
                new_node = dict(node)
                data = dict(new_node.get("data", {}))
                header = data.get("header", "")
                data["content"] = content
                data["label"] = f"{header}\n\n{content}" if header else content
                new_node["data"] = data
                new_nodes.append(new_node)
            else:
                new_nodes.append(node)

        self.nodes = new_nodes

    async def _wait_for_drag_end(self):
        """Pause updates while the user is dragging to avoid flicker."""
        while self.is_dragging:
            await asyncio.sleep(0.05)

    @rx.event
    def handle_nodes_change(self, changes: List[Dict[str, Any]]):
        """Handle node changes - required for React Flow controlled mode to enable dragging.

        This is a generator function that yields after each update to ensure
        the UI is updated immediately during drag operations.
        """
        if not changes or not self.nodes:
            return

        dragging_flags = [
            change.get("dragging")
            for change in changes
            if change.get("type") == "position" and "dragging" in change
        ]
        if dragging_flags:
            self.is_dragging = any(dragging_flags)

        # Build a map of node id to index for faster lookup
        node_index_map = {node["id"]: i for i, node in enumerate(self.nodes)}

        # Track updates
        position_updates = {}

        for change in changes:
            change_type = change.get("type")
            node_id = change.get("id")

            if not node_id or node_id not in node_index_map:
                continue

            if change_type == "position":
                position = change.get("position")
                if position and isinstance(position, dict) and "x" in position and "y" in position:
                    position_updates[node_id] = {"x": position["x"], "y": position["y"]}

        if not position_updates:
            return

        # Create new nodes list with updated positions
        new_nodes = list(self.nodes)
        for node_id, position in position_updates.items():
            node_index = node_index_map[node_id]
            new_node = dict(new_nodes[node_index])
            new_node["position"] = position
            new_nodes[node_index] = new_node

        self.nodes = new_nodes

        if dragging_flags and not any(dragging_flags):
            new_positions = dict(self.node_positions)
            new_positions.update(position_updates)
            self.node_positions = new_positions

        yield  # Yield to allow UI to update during drag

    @rx.event
    async def start_conversation(self):
        """Start a new conversation and build the flow visualization."""
        if not self.user_prompt.strip():
            self.error_message = "Please enter a prompt"
            return

        self.is_loading = True
        self.error_message = ""
        self.loading_status = "Waiting for Claude..."
        logger.info(f"Starting flow conversation with prompt: {self.user_prompt[:50]}...")

        # Initialize flow with prompt node - show full prompt
        self.nodes = [
            create_node(
                node_id="prompt",
                node_type=NODE_PROMPT,
                label=f"PROMPT\n\n{self.user_prompt}",
                position={"x": 300, "y": 50},
                data={"content": self.user_prompt},
                style=NODE_STYLES[NODE_PROMPT]
            )
        ]
        self.edges = []
        yield

        try:
            conversation = Conversation(
                id=str(uuid.uuid4()),
                user_prompt=self.user_prompt,
                rounds=[],
                status=ConvergenceStatus.PENDING,
                mode=ConversationMode.CONVERGENCE
            )

            first_round = Round(round_number=1)

            # Step 1: Stream Claude response
            anthropic_service = self._create_anthropic_service()
            claude_response = Response(provider=LLMProvider.ANTHROPIC, content="")
            first_round.claude_response = claude_response

            conversation.rounds = [first_round]
            self.conversation_data = conversation.to_dict()
            await self._wait_for_drag_end()
            self._build_flow_from_conversation()
            yield

            claude_buffer: List[str] = []
            last_flush = time.monotonic()
            async for delta in anthropic_service.stream_response(
                self.user_prompt,
                system_prompt=self.conv_claude_system
            ):
                if not delta:
                    continue
                claude_buffer.append(delta)
                if self.is_dragging:
                    yield
                    continue
                now = time.monotonic()
                if now - last_flush < STREAM_UPDATE_INTERVAL_SEC:
                    continue
                claude_response.content += "".join(claude_buffer)
                claude_buffer = []
                self._update_node_content("claude_r1", claude_response.content)
                last_flush = now
                yield

            if claude_buffer:
                while self.is_dragging:
                    await asyncio.sleep(0.05)
                claude_response.content += "".join(claude_buffer)
                self._update_node_content("claude_r1", claude_response.content)
                yield

            self.conversation_data = conversation.to_dict()
            logger.info(f"Claude response received ({len(claude_response.content)} chars)")

            # Step 2: Stream GPT response
            self.loading_status = "Waiting for GPT..."
            openai_service = self._create_openai_service()
            openai_response = Response(provider=LLMProvider.OPENAI, content="")
            first_round.openai_response = openai_response

            self.conversation_data = conversation.to_dict()
            await self._wait_for_drag_end()
            self._build_flow_from_conversation()
            yield

            openai_buffer: List[str] = []
            last_flush = time.monotonic()
            async for delta in openai_service.stream_response(
                self.user_prompt,
                developer_message=self.conv_gpt_system
            ):
                if not delta:
                    continue
                openai_buffer.append(delta)
                if self.is_dragging:
                    yield
                    continue
                now = time.monotonic()
                if now - last_flush < STREAM_UPDATE_INTERVAL_SEC:
                    continue
                openai_response.content += "".join(openai_buffer)
                openai_buffer = []
                self._update_node_content("gpt_r1", openai_response.content)
                last_flush = now
                yield

            if openai_buffer:
                while self.is_dragging:
                    await asyncio.sleep(0.05)
                openai_response.content += "".join(openai_buffer)
                self._update_node_content("gpt_r1", openai_response.content)
                yield

            self.conversation_data = conversation.to_dict()
            logger.info(f"GPT response received ({len(openai_response.content)} chars)")

            storage = self._create_storage()
            await storage.save(conversation)
            logger.info(f"Flow conversation started: {conversation.id}")

        except Exception as e:
            logger.error(f"Error starting flow conversation: {e}", exc_info=True)
            self.error_message = f"Error: {str(e)}"
            self.conversation_data = {}
            self.nodes = []
            self.edges = []

        finally:
            self.is_loading = False
            self.loading_status = ""

    @rx.event
    async def continue_conversation(self):
        """Continue the conversation with critique rounds."""
        if not self.conversation_data or not self.can_continue:
            return

        self.is_loading = True
        self.error_message = ""
        self.loading_status = "Waiting for Claude's critique..."
        yield

        try:
            conversation = self.conversation
            if not conversation:
                raise ValueError("Failed to deserialize conversation")

            previous_round = conversation.rounds[-1]
            round_number = len(conversation.rounds) + 1

            if not previous_round.claude_response or not previous_round.openai_response:
                raise ValueError("Previous round must have both responses")

            logger.info(f"Continuing flow conversation, round {round_number}")

            new_round = Round(
                round_number=round_number,
                claude_response=previous_round.claude_response,
                openai_response=previous_round.openai_response
            )

            # Step 1: Claude's critique
            anthropic_service = self._create_anthropic_service()
            claude_critique = Response(provider=LLMProvider.ANTHROPIC, content="", is_critique=True)
            openai_critique = Response(provider=LLMProvider.OPENAI, content="", is_critique=True)
            new_round.claude_critique = claude_critique
            new_round.openai_critique = openai_critique

            conversation.rounds.append(new_round)
            self.conversation_data = conversation.to_dict()
            await self._wait_for_drag_end()
            self._build_flow_from_conversation()
            yield

            claude_buffer: List[str] = []
            last_flush = time.monotonic()
            async for delta in anthropic_service.stream_critique(
                original_prompt=conversation.user_prompt,
                other_response=previous_round.openai_response,
                own_previous=previous_round.claude_response,
                system_prompt=self.conv_claude_critique_system,
                critique_instruction=self.conv_claude_critique_instruction
            ):
                if not delta:
                    continue
                claude_buffer.append(delta)
                if self.is_dragging:
                    yield
                    continue
                now = time.monotonic()
                if now - last_flush < STREAM_UPDATE_INTERVAL_SEC:
                    continue
                claude_critique.content += "".join(claude_buffer)
                claude_buffer = []
                self._update_node_content(f"claude_r{round_number}", claude_critique.content)
                last_flush = now
                yield

            if claude_buffer:
                while self.is_dragging:
                    await asyncio.sleep(0.05)
                claude_critique.content += "".join(claude_buffer)
                self._update_node_content(f"claude_r{round_number}", claude_critique.content)
                yield

            claude_critique.declares_convergence = "CONVERGENCE DECLARED" in claude_critique.content.upper()
            self.conversation_data = conversation.to_dict()
            logger.info(f"Claude critique received ({len(claude_critique.content)} chars)")

            # Step 2: GPT's critique
            self.loading_status = "Waiting for GPT's critique..."
            openai_service = self._create_openai_service()
            self.conversation_data = conversation.to_dict()
            yield

            openai_buffer: List[str] = []
            last_flush = time.monotonic()
            async for delta in openai_service.stream_critique(
                original_prompt=conversation.user_prompt,
                other_response=previous_round.claude_response,
                own_previous=previous_round.openai_response,
                developer_message=self.conv_gpt_critique_system,
                critique_instruction=self.conv_gpt_critique_instruction
            ):
                if not delta:
                    continue
                openai_buffer.append(delta)
                if self.is_dragging:
                    yield
                    continue
                now = time.monotonic()
                if now - last_flush < STREAM_UPDATE_INTERVAL_SEC:
                    continue
                openai_critique.content += "".join(openai_buffer)
                openai_buffer = []
                self._update_node_content(f"gpt_r{round_number}", openai_critique.content)
                last_flush = now
                yield

            if openai_buffer:
                while self.is_dragging:
                    await asyncio.sleep(0.05)
                openai_critique.content += "".join(openai_buffer)
                self._update_node_content(f"gpt_r{round_number}", openai_critique.content)
                yield

            openai_critique.declares_convergence = "CONVERGENCE DECLARED" in openai_critique.content.upper()
            conversation.rounds[-1] = new_round
            self.conversation_data = conversation.to_dict()
            logger.info(f"GPT critique received ({len(openai_critique.content)} chars)")

            if self.auto_convergence:
                convergence_detector = ConvergenceDetector()
                status = convergence_detector.evaluate_round(new_round)
                conversation.status = status
                self.conversation_data = conversation.to_dict()
                await self._wait_for_drag_end()
                self._build_flow_from_conversation()
                logger.info(f"Convergence status: {status}")

            storage = self._create_storage()
            await storage.save(conversation)

        except Exception as e:
            logger.error(f"Error continuing flow conversation: {e}", exc_info=True)
            self.error_message = f"Error: {str(e)}"

        finally:
            self.is_loading = False
            self.loading_status = ""

    @rx.event
    def reset_conversation(self):
        """Reset the conversation and clear the flow."""
        logger.info("Resetting flow conversation")

        if self.conversation_data:
            conv_id = self.conversation_data.get("id")
            if conv_id:
                try:
                    import asyncio
                    storage = self._create_storage()
                    asyncio.create_task(storage.delete(conv_id))
                except Exception as e:
                    logger.error(f"Error deleting conversation: {e}")

        self.conversation_data = {}
        self.user_prompt = ""
        self.error_message = ""
        self.loading_status = ""
        self.is_loading = False
        self.nodes = []
        self.edges = []
        self.node_positions = {}  # Clear saved positions
        self.selected_node_id = ""
        self.selected_node_content = ""
        self.selected_node_type = ""
        self.content_dialog_open = False
