"""React Flow based LLM Convergence Dialogue Page."""
import reflex as rx
from .flow_state import FlowState
from .components.reactflow import react_flow, background, controls, mini_map, panel


def flow_header() -> rx.Component:
    """Header for the flow page."""
    return rx.hstack(
        rx.hstack(
            rx.text(rx.icon("git-branch"), font_size="2.5rem"),
            rx.heading(
                "Reasonance Flow",
                size="7",
                weight="bold",
                style={
                    "background": "linear-gradient(135deg, var(--accent-9) 0%, var(--accent-11) 100%)",
                    "-webkit-background-clip": "text",
                    "-webkit-text-fill-color": "transparent",
                    "background-clip": "text",
                },
            ),
            spacing="2",
            align="center",
        ),
        rx.tooltip(
            rx.icon("info", size=14, color="gray", cursor="help"),
            content="Visual node-based workflow showing Claude and GPT collaboration",
        ),
        rx.spacer(),
        rx.hstack(
            rx.text(FlowState.anthropic_model, size="1", color="gray", font_family="monospace"),
            rx.text("•", color="gray", size="1"),
            rx.text(FlowState.openai_model, size="1", color="gray", font_family="monospace"),
            spacing="1",
        ),
        rx.link(
            rx.icon("layout-template", size=16, color="gray"),
            href="/",
            title="Switch to Classic View",
        ),
        width="100%",
        align="center",
        spacing="3",
        padding="0.75rem 0",
        border_bottom="1px solid var(--gray-a3)",
        margin_bottom="0.75rem",
    )


def prompt_input_flow() -> rx.Component:
    """Prompt input section matching the main page interface."""
    return rx.vstack(
        # Top row: Prompt + Start button
        rx.hstack(
            # Prompt input
            rx.box(
                rx.vstack(
                    rx.hstack(
                        rx.icon("message-square", size=14, color="var(--accent-9)"),
                        rx.text("Prompt", weight="medium", size="2"),
                        spacing="1",
                        align="center",
                    ),
                    rx.text_area(
                        value=FlowState.user_prompt,
                        on_change=FlowState.set_prompt,
                        placeholder="What should Claude and GPT discuss?",
                        rows="3",
                        width="100%",
                        disabled=FlowState.is_loading,
                        style={
                            "border_radius": "8px",
                            "padding": "0.75rem",
                            "font_size": "14px",
                            "line_height": "1.5",
                            "resize": "vertical",
                        },
                    ),
                    # Example prompts
                    rx.hstack(
                        rx.text("Examples:", size="1", color="gray"),
                        rx.button(
                            "Architecture",
                            on_click=FlowState.set_prompt("What are the key benefits of modular architecture in software design?"),
                            variant="ghost",
                            size="1",
                            cursor="pointer",
                        ),
                        rx.button(
                            "Async vs Parallel",
                            on_click=FlowState.set_prompt("Explain the difference between asynchronous and parallel programming"),
                            variant="ghost",
                            size="1",
                            cursor="pointer",
                        ),
                        rx.button(
                            "AI Ethics",
                            on_click=FlowState.set_prompt("What are the ethical implications of AI in healthcare?"),
                            variant="ghost",
                            size="1",
                            cursor="pointer",
                        ),
                        wrap="wrap",
                        spacing="1",
                        align="center",
                    ),
                    spacing="2",
                    width="100%",
                ),
                flex="1",
                padding="0.75rem",
                background="var(--gray-a1)",
                border_radius="12px",
                border="1px solid var(--gray-a3)",
            ),
            # Start button
            rx.button(
                rx.cond(
                    FlowState.is_loading,
                    rx.vstack(
                        rx.spinner(size="2"),
                        rx.text(FlowState.loading_status, size="1"),
                        spacing="1",
                        align="center",
                    ),
                    rx.vstack(
                        rx.icon("play", size=24),
                        rx.text("Start", size="2", weight="bold"),
                        spacing="1",
                        align="center",
                    ),
                ),
                on_click=FlowState.start_conversation,
                disabled=FlowState.is_loading | ~FlowState.can_start_conversation,
                loading=FlowState.is_loading,
                size="3",
                style={
                    "border_radius": "12px",
                    "padding": "1.5rem 2rem",
                    "min_height": "100px",
                },
            ),
            spacing="3",
            width="100%",
            align="stretch",
        ),

        # Bottom row: Mode selector and Model settings
        rx.box(
            rx.hstack(
                # Mode selector
                rx.hstack(
                    rx.icon("git-branch", size=16, color="var(--accent-9)"),
                    rx.text("Mode", weight="medium", size="2"),
                    rx.segmented_control.root(
                        rx.segmented_control.item("Convergence", value="convergence"),
                        rx.segmented_control.item("Peer Review", value="peer_review"),
                        default_value="convergence",
                        value=FlowState.conversation_mode,
                        on_change=lambda val: FlowState.set_conversation_mode(val),
                        size="1",
                    ),
                    spacing="2",
                    align="center",
                ),

                # Auto toggle
                rx.hstack(
                    rx.switch(
                        checked=FlowState.auto_convergence,
                        on_change=FlowState.toggle_auto_convergence,
                        size="1",
                    ),
                    rx.text("Auto", size="1", color="gray"),
                    rx.tooltip(
                        rx.icon("info", size=12, color="gray", cursor="help"),
                        content="When OFF, you can add context before each review step",
                    ),
                    spacing="1",
                    align="center",
                ),

                rx.divider(orientation="vertical", size="1"),

                rx.hstack(
                    rx.icon("settings-2", size=16, color="var(--accent-9)"),
                    rx.text("Models", weight="medium", size="2"),
                    spacing="2",
                    align="center",
                ),

                rx.divider(orientation="vertical", size="1"),

                # GPT Settings
                rx.hstack(
                    rx.box(
                        rx.text("GPT", size="1", weight="bold"),
                        background="linear-gradient(135deg, #10a37f 0%, #1a7f5c 100%)",
                        padding="0.2rem 0.5rem",
                        border_radius="4px",
                        color="white",
                    ),
                    rx.select(
                        ["gpt-5.1-codex-max","gpt-5.2-codex","gpt-5-nano","gpt-5.2", "gpt-5.2-pro"],
                        value=FlowState.openai_model,
                        on_change=FlowState.set_openai_model,
                        size="2",
                    ),
                    rx.hstack(
                        rx.text("Effort:", size="2", color="gray"),
                        rx.select(
                            ["none", "low", "medium", "high", "xhigh"],
                            value=FlowState.openai_effort,
                            on_change=FlowState.set_openai_effort,
                            size="2",
                            disabled=FlowState.openai_model == "gpt-5.2-pro",
                        ),
                        spacing="2",
                        align="center",
                    ),
                    rx.cond(
                        FlowState.show_pro_confirmation,
                        rx.hstack(
                            rx.icon("triangle-alert", size=14, color="amber"),
                            rx.checkbox(
                                checked=FlowState.gpt_pro_confirmed,
                                on_change=FlowState.toggle_gpt_pro_confirmation,
                                size="2",
                            ),
                            rx.text("Confirm", size="1", color="amber"),
                            spacing="1",
                            align="center",
                        ),
                    ),
                    spacing="2",
                    align="center",
                ),

                rx.divider(orientation="vertical", size="1"),

                # Claude Settings
                rx.hstack(
                    rx.box(
                        rx.text("Claude", size="1", weight="bold"),
                        background="linear-gradient(135deg, #d97706 0%, #b45309 100%)",
                        padding="0.2rem 0.5rem",
                        border_radius="4px",
                        color="white",
                    ),
                    rx.select(
                        ["claude-sonnet-4-5", "claude-opus-4-5-20251101"],
                        value=FlowState.anthropic_model,
                        on_change=FlowState.set_anthropic_model,
                        size="2",
                    ),
                    rx.hstack(
                        rx.text("Thinking:", size="2", color="gray"),
                        rx.switch(
                            checked=FlowState.anthropic_thinking_enabled,
                            on_change=FlowState.toggle_anthropic_thinking,
                            size="2",
                        ),
                        rx.cond(
                            FlowState.anthropic_thinking_enabled,
                            rx.badge("16k tokens", size="1", variant="soft"),
                        ),
                        spacing="2",
                        align="center",
                    ),
                    spacing="2",
                    align="center",
                ),

                rx.divider(orientation="vertical", size="1"),

                # Settings button
                rx.button(
                    rx.icon("settings", size=14),
                    rx.text("Prompts", size="1"),
                    on_click=FlowState.open_settings_dialog,
                    variant="ghost",
                    size="1",
                ),

                spacing="4",
                align="center",
                width="100%",
                flex_wrap="wrap",
            ),
            padding="0.75rem 1rem",
            background="var(--gray-a2)",
            border_radius="10px",
            border="1px solid var(--gray-a3)",
            width="100%",
        ),

        # Error message
        rx.cond(
            FlowState.error_message != "",
            rx.callout(
                FlowState.error_message,
                icon="triangle-alert",
                color="red",
                size="1",
            ),
        ),

        spacing="3",
        width="100%",
    )


def flow_controls() -> rx.Component:
    """Control bar for the flow visualization."""
    return rx.hstack(
        rx.badge(
            FlowState.status_display,
            color_scheme=rx.cond(
                FlowState.status_display == "Converged",
                "green",
                rx.cond(
                    FlowState.status_display == "In Progress",
                    "amber",
                    "gray"
                )
            ),
            size="2",
        ),
        rx.text(
            f"Round {FlowState.current_round_number} / {FlowState.max_rounds}",
            size="2",
            color="gray",
        ),
        rx.spacer(),
        rx.cond(
            FlowState.is_loading,
            rx.hstack(
                rx.spinner(size="1"),
                rx.text(FlowState.loading_status, size="2", color="gray"),
                spacing="2",
            ),
        ),
        rx.button(
            rx.hstack(
                rx.icon("arrow-right", size=16),
                rx.text("Continue"),
                spacing="2",
            ),
            on_click=FlowState.continue_conversation,
            disabled=~FlowState.can_continue,
            variant="soft",
            size="2",
        ),
        rx.button(
            rx.hstack(
                rx.icon("rotate-ccw", size=16),
                rx.text("Reset"),
                spacing="2",
            ),
            on_click=FlowState.reset_conversation,
            variant="soft",
            color_scheme="red",
            size="2",
        ),
        rx.button(
            rx.hstack(
                rx.icon("settings", size=16),
                spacing="1",
            ),
            on_click=FlowState.open_settings_dialog,
            variant="ghost",
            size="2",
        ),
        width="100%",
        spacing="3",
        padding="0.75rem 1rem",
        style={
            "background": "var(--gray-2)",
            "borderRadius": "12px",
            "border": "1px solid var(--gray-a3)",
        },
    )


def flow_canvas() -> rx.Component:
    """The main React Flow canvas."""
    return rx.box(
        react_flow(
            background(
                variant="dots",
                gap=20,
                size=1,
                color="#4a4a4a",
            ),
            controls(),
            mini_map(
                node_color="#666",
                mask_color="rgba(0, 0, 0, 0.2)",
            ),
            nodes=FlowState.nodes,
            edges=FlowState.edges,
            fit_view=True,
            min_zoom=0.1,
            max_zoom=2.0,
            nodes_draggable=True,
            on_node_click=FlowState.handle_node_click,
            on_nodes_change=FlowState.handle_nodes_change,
            on_node_drag_start=FlowState.handle_node_drag_start,
            on_node_drag_stop=FlowState.handle_node_drag_stop,
            # Use key to force re-render when nodes change
            key=FlowState.flow_key,
            style={
                "width": "100%",
                "height": "100%",
                "background": "#1a1a2e",
            },
        ),
        width="100%",
        height="800px",
        style={
            "borderRadius": "16px",
            "border": "1px solid var(--gray-a3)",
            "overflow": "hidden",
        },
    )


def content_dialog() -> rx.Component:
    """Dialog for viewing node content."""
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.hstack(
                    rx.cond(
                        FlowState.selected_node_type == "prompt",
                        rx.badge("Prompt", color_scheme="purple"),
                        rx.cond(
                            FlowState.selected_node_type == "claude",
                            rx.badge("Claude", color_scheme="orange"),
                            rx.cond(
                                FlowState.selected_node_type == "gpt",
                                rx.badge("GPT", color_scheme="green"),
                                rx.badge("Content", color_scheme="gray"),
                            )
                        )
                    ),
                    rx.text("Response Content", weight="bold"),
                    rx.spacer(),
                    rx.button(
                        rx.icon("copy", size=14),
                        rx.text("Copy", size="1"),
                        on_click=rx.set_clipboard(FlowState.selected_node_content),
                        variant="soft",
                        size="1",
                        cursor="pointer",
                    ),
                    spacing="2",
                    align="center",
                    width="100%",
                )
            ),
            rx.dialog.description(
                rx.scroll_area(
                    rx.markdown(
                        FlowState.selected_node_content,
                        style={
                            "padding": "1rem",
                            "background": "var(--gray-2)",
                            "borderRadius": "8px",
                            "fontSize": "0.9rem",
                            "lineHeight": "1.6",
                        },
                    ),
                    type="auto",
                    scrollbars="vertical",
                    style={
                        "maxHeight": "60vh",
                    },
                ),
            ),
            rx.dialog.close(
                rx.button(
                    "Close",
                    variant="soft",
                    size="2",
                ),
            ),
            style={
                "maxWidth": "800px",
                "width": "90vw",
            },
        ),
        open=FlowState.content_dialog_open,
        on_open_change=FlowState.close_content_dialog,
    )


def settings_dialog_flow() -> rx.Component:
    """Settings dialog for the flow page."""
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title("Settings"),
            rx.tabs.root(
                rx.tabs.list(
                    rx.tabs.trigger("API Keys", value="api"),
                    rx.tabs.trigger("Prompts", value="prompts"),
                ),
                rx.tabs.content(
                    rx.vstack(
                        rx.text(
                            "Enter your API keys (one per line):",
                            size="2",
                            color="gray",
                        ),
                        rx.text_area(
                            value=FlowState.api_keys_text,
                            on_change=FlowState.set_api_keys_text,
                            placeholder="OPENAI_API_KEY=sk-...\nANTHROPIC_API_KEY=sk-ant-...",
                            style={
                                "width": "100%",
                                "minHeight": "100px",
                                "fontFamily": "monospace",
                                "fontSize": "0.85rem",
                            },
                        ),
                        rx.callout(
                            "API keys are stored in memory only and are not persisted.",
                            icon="info",
                            color="blue",
                            size="1",
                        ),
                        width="100%",
                        spacing="3",
                        padding="1rem 0",
                    ),
                    value="api",
                ),
                rx.tabs.content(
                    rx.vstack(
                        rx.text(
                            "System prompts for Claude and GPT:",
                            size="2",
                            color="gray",
                        ),
                        rx.text("Claude System Prompt", size="1", weight="bold"),
                        rx.text_area(
                            value=FlowState.conv_claude_system,
                            on_change=FlowState.set_conv_claude_system,
                            style={
                                "width": "100%",
                                "minHeight": "80px",
                                "fontSize": "0.85rem",
                            },
                        ),
                        rx.text("GPT System Prompt", size="1", weight="bold"),
                        rx.text_area(
                            value=FlowState.conv_gpt_system,
                            on_change=FlowState.set_conv_gpt_system,
                            style={
                                "width": "100%",
                                "minHeight": "80px",
                                "fontSize": "0.85rem",
                            },
                        ),
                        width="100%",
                        spacing="2",
                        padding="1rem 0",
                    ),
                    value="prompts",
                ),
                default_value="api",
                style={"width": "100%"},
            ),
            rx.dialog.close(
                rx.button(
                    "Close",
                    variant="soft",
                    size="2",
                ),
            ),
            style={
                "maxWidth": "600px",
                "width": "90vw",
            },
        ),
        open=FlowState.settings_dialog_open,
        on_open_change=FlowState.close_settings_dialog,
    )


def flow_legend() -> rx.Component:
    """Legend explaining the node colors."""
    return rx.hstack(
        rx.hstack(
            rx.box(
                width="16px",
                height="16px",
                style={
                    "background": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
                    "borderRadius": "4px",
                },
            ),
            rx.text("Prompt", size="1", color="gray"),
            spacing="1",
            align="center",
        ),
        rx.hstack(
            rx.box(
                width="16px",
                height="16px",
                style={
                    "background": "linear-gradient(135deg, #f97316 0%, #ea580c 100%)",
                    "borderRadius": "4px",
                },
            ),
            rx.text("Claude", size="1", color="gray"),
            spacing="1",
            align="center",
        ),
        rx.hstack(
            rx.box(
                width="16px",
                height="16px",
                style={
                    "background": "linear-gradient(135deg, #10b981 0%, #059669 100%)",
                    "borderRadius": "4px",
                },
            ),
            rx.text("GPT", size="1", color="gray"),
            spacing="1",
            align="center",
        ),
        rx.hstack(
            rx.box(
                width="16px",
                height="16px",
                style={
                    "background": "linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%)",
                    "borderRadius": "50%",
                },
            ),
            rx.text("Converged", size="1", color="gray"),
            spacing="1",
            align="center",
        ),
        spacing="4",
        padding="0.5rem 1rem",
        style={
            "background": "var(--gray-2)",
            "borderRadius": "8px",
            "border": "1px solid var(--gray-a3)",
        },
    )


def empty_flow_state() -> rx.Component:
    """Shown when no conversation is active."""
    return rx.vstack(
        rx.icon("git-branch", size=64, color="gray"),
        rx.text(
            "Start a conversation to see the flow visualization",
            size="3",
            color="gray",
        ),
        rx.text(
            "Click on nodes to view their content",
            size="2",
            color="gray",
        ),
        spacing="3",
        align="center",
        justify="center",
        height="400px",
        width="100%",
        style={
            "background": "var(--gray-2)",
            "borderRadius": "16px",
            "border": "1px dashed var(--gray-a5)",
        },
    )


def flow_page() -> rx.Component:
    """Main flow page layout."""
    return rx.box(
        rx.box(
            rx.vstack(
                flow_header(),

                # Show prompt input when NO conversation
                rx.cond(
                    ~FlowState.has_conversation,
                    rx.vstack(
                        prompt_input_flow(),
                        empty_flow_state(),
                        width="100%",
                        spacing="3",
                    ),
                ),

                # Show flow canvas when HAS conversation
                rx.cond(
                    FlowState.has_conversation,
                    rx.vstack(
                        flow_controls(),
                        flow_canvas(),
                        flow_legend(),
                        width="100%",
                        spacing="3",
                    ),
                ),

                width="100%",
                spacing="3",
                padding_y="0.5rem",
            ),
            width="100%",
            padding_x="1.5rem",
        ),
        # Dialogs
        content_dialog(),
        settings_dialog_flow(),
        width="100%",
        min_height="100vh",
        background="var(--gray-1)",
    )
