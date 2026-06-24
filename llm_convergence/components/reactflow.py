"""React Flow components wrapped for Reflex."""
import reflex as rx
from typing import Any, Dict, List, Optional, Set


class ReactFlowLib(rx.Component):
    """Base component for React Flow library."""

    library = "reactflow@11.11.4"

    @staticmethod
    def _get_custom_code() -> Optional[str]:
        return """
import 'reactflow/dist/style.css';
import { useState, useMemo } from 'react';
import { Handle, Position } from 'reactflow';
"""


class ReactFlow(ReactFlowLib):
    """Main React Flow container component with custom node types."""

    tag = "ReactFlow"

    # Node and edge data - controlled mode
    nodes: rx.Var[List[Dict[str, Any]]]
    edges: rx.Var[List[Dict[str, Any]]]

    # Node and edge data - uncontrolled mode (use these instead for internal position management)
    default_nodes: rx.Var[List[Dict[str, Any]]]
    default_edges: rx.Var[List[Dict[str, Any]]]

    def _get_hooks(self) -> str | None:
        """Define custom node types using React hooks."""
        return """
const CustomNodeComponent = memo(({ data, selected }) => {
    const [copied, setCopied] = useState(false);

    const handleCopy = (e) => {
        e.stopPropagation();
        const content = data.content || '';
        navigator.clipboard.writeText(content).then(() => {
            setCopied(true);
            setTimeout(() => setCopied(false), 2000);
        });
    };

    const markdownComponents = useMemo(() => ({
        h1: ({ children }) => (
            <h1 style={{ fontSize: '16px', fontWeight: '700', margin: '0.4rem 0 0.2rem' }}>{children}</h1>
        ),
        h2: ({ children }) => (
            <h2 style={{ fontSize: '15px', fontWeight: '700', margin: '0.35rem 0 0.2rem' }}>{children}</h2>
        ),
        h3: ({ children }) => (
            <h3 style={{ fontSize: '14px', fontWeight: '600', margin: '0.3rem 0 0.15rem' }}>{children}</h3>
        ),
        h4: ({ children }) => (
            <h4 style={{ fontSize: '13px', fontWeight: '600', margin: '0.25rem 0 0.1rem' }}>{children}</h4>
        ),
        h5: ({ children }) => (
            <h5 style={{ fontSize: '12px', fontWeight: '600', margin: '0.2rem 0 0.1rem' }}>{children}</h5>
        ),
        h6: ({ children }) => (
            <h6 style={{ fontSize: '12px', fontWeight: '500', margin: '0.2rem 0 0.1rem' }}>{children}</h6>
        ),
        p: ({ children }) => (
            <p style={{ margin: '0.35rem 0' }}>{children}</p>
        ),
        ul: ({ children }) => (
            <ul style={{ margin: '0.3rem 0', paddingLeft: '1.2rem' }}>{children}</ul>
        ),
        ol: ({ children }) => (
            <ol style={{ margin: '0.3rem 0', paddingLeft: '1.2rem' }}>{children}</ol>
        ),
        li: ({ children }) => (
            <li style={{ margin: '0.15rem 0' }}>{children}</li>
        ),
        blockquote: ({ children }) => (
            <blockquote
                style={{
                    borderLeft: '3px solid rgba(255,255,255,0.35)',
                    margin: '0.35rem 0',
                    paddingLeft: '0.6rem',
                    opacity: 0.9,
                }}
            >
                {children}
            </blockquote>
        ),
        a: ({ children, node, ...props }) => (
            <a style={{ color: 'inherit', textDecoration: 'underline' }} {...props}>{children}</a>
        ),
        img: ({ node, ...props }) => (
            <img style={{ maxWidth: '100%', borderRadius: '6px' }} {...props} />
        ),
        hr: () => (
            <hr style={{ border: 0, borderTop: '1px solid rgba(255,255,255,0.2)', margin: '0.5rem 0' }} />
        ),
        table: ({ children }) => (
            <table style={{ width: '100%', borderCollapse: 'collapse', margin: '0.35rem 0' }}>{children}</table>
        ),
        th: ({ children }) => (
            <th style={{ border: '1px solid rgba(255,255,255,0.2)', padding: '0.35rem 0.5rem', textAlign: 'left' }}>
                {children}
            </th>
        ),
        td: ({ children }) => (
            <td style={{ border: '1px solid rgba(255,255,255,0.2)', padding: '0.35rem 0.5rem' }}>
                {children}
            </td>
        ),
        code: ({ inline, className, children, node, ...props }) => {
            if (inline) {
                return (
                    <code
                        style={{
                            fontFamily: 'monospace',
                            fontSize: '0.85em',
                            padding: '0.1rem 0.25rem',
                            borderRadius: '4px',
                            background: 'rgba(0,0,0,0.2)',
                        }}
                        {...props}
                    >
                        {children}
                    </code>
                );
            }
            const codeText = Array.isArray(children) ? children.join("") : children;
            return (
                <pre
                    style={{
                        margin: '0.35rem 0',
                        padding: '0.5rem',
                        borderRadius: '6px',
                        background: 'rgba(0,0,0,0.25)',
                        overflowX: 'auto',
                        fontFamily: 'monospace',
                        fontSize: '0.85em',
                    }}
                >
                    <code className={className} {...props}>{codeText}</code>
                </pre>
            );
        },
    }), []);

    const baseStyle = data.style || {};
    const nodeHeight = baseStyle.height || baseStyle.maxHeight;

    const nodeStyle = {
        ...baseStyle,
        position: 'relative',
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
        boxSizing: 'border-box',
        ...(nodeHeight ? { height: nodeHeight, maxHeight: nodeHeight, minHeight: nodeHeight } : {}),
    };

    const headerStyle = {
        fontWeight: 'bold',
        fontSize: '14px',
        marginBottom: '8px',
        paddingBottom: '8px',
        borderBottom: '1px solid rgba(255,255,255,0.2)',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
    };

    const copyButtonStyle = {
        background: 'rgba(255,255,255,0.2)',
        border: 'none',
        borderRadius: '4px',
        padding: '4px 8px',
        cursor: 'pointer',
        fontSize: '11px',
        color: 'inherit',
        display: 'flex',
        alignItems: 'center',
        gap: '4px',
    };

    const contentStyle = {
        fontSize: '12px',
        lineHeight: '1.6',
        flex: '1 1 auto',
        minHeight: 0,
        overflowY: 'auto',
        overflowX: 'hidden',
        textAlign: 'left',
        whiteSpace: 'normal',
        wordBreak: 'break-word',
    };

    const header = data.header || '';
    const content = data.content || '';

    return (
        <div style={nodeStyle}>
            <Handle type="target" position={Position.Top} style={{ background: '#555' }} />
            <div style={headerStyle}>
                <span>{header}</span>
                <button style={copyButtonStyle} onClick={handleCopy} title="Copy content">
                    {copied ? '✓' : '📋'}
                </button>
            </div>
            <div style={contentStyle}>
                <ReactMarkdown
                    components={markdownComponents}
                    remarkPlugins={[remarkMath, remarkGfm, remarkUnwrapImages]}
                    rehypePlugins={[rehypeKatex, rehypeRaw]}
                >
                    {content}
                </ReactMarkdown>
            </div>
            <Handle type="source" position={Position.Bottom} style={{ background: '#555' }} />
        </div>
    );
});

const nodeTypes = useMemo(() => ({ custom: CustomNodeComponent }), []);
"""

    def _render(self, props: dict[str, Any] | None = None):
        """Override render to inject nodeTypes prop."""
        tag = super()._render(props)
        # Add nodeTypes as a raw JS reference - _js_expr is the JS variable name
        tag = tag.add_props(nodeTypes=rx.Var("nodeTypes"))
        return tag

    # Viewport settings
    fit_view: rx.Var[bool] = True
    min_zoom: rx.Var[float] = 0.1
    max_zoom: rx.Var[float] = 2.0

    # Interaction settings
    nodes_draggable: rx.Var[bool] = True
    nodes_connectable: rx.Var[bool] = True
    elements_selectable: rx.Var[bool] = True
    pan_on_drag: rx.Var[bool] = True
    zoom_on_scroll: rx.Var[bool] = True

    # Style
    style: rx.Var[Dict[str, Any]] = {"width": "100%", "height": "600px"}

    # Event handlers - use proper Reflex EventHandler syntax
    on_nodes_change: rx.EventHandler[lambda changes: [changes]]
    on_edges_change: rx.EventHandler[lambda changes: [changes]]
    on_connect: rx.EventHandler[lambda connection: [connection]]
    on_node_click: rx.EventHandler[lambda event, node: [node]]
    on_edge_click: rx.EventHandler[lambda event, edge: [edge]]
    on_node_drag_stop: rx.EventHandler[lambda event, node: [node]]
    on_node_drag_start: rx.EventHandler[lambda event, node: [node]]
    on_init: rx.EventHandler[lambda instance: [instance]]


class Background(ReactFlowLib):
    """Background pattern component for React Flow."""

    tag = "Background"

    variant: rx.Var[str] = "dots"  # "dots", "lines", "cross"
    gap: rx.Var[int] = 16
    size: rx.Var[int] = 1
    color: rx.Var[str] = "#81818a"


class Controls(ReactFlowLib):
    """Zoom and pan controls for React Flow."""

    tag = "Controls"

    show_zoom: rx.Var[bool] = True
    show_fit_view: rx.Var[bool] = True
    show_interactive: rx.Var[bool] = True


class MiniMap(ReactFlowLib):
    """Mini map overview component for React Flow."""

    tag = "MiniMap"

    node_color: rx.Var[str] = "#e2e2e2"
    node_stroke_color: rx.Var[str] = "#888"
    node_stroke_width: rx.Var[int] = 3
    mask_color: rx.Var[str] = "rgb(240, 240, 240, 0.6)"


class Panel(ReactFlowLib):
    """Panel component for overlays on the flow canvas."""

    tag = "Panel"

    position: rx.Var[str] = "top-left"  # "top-left", "top-right", "bottom-left", "bottom-right", "top-center", "bottom-center"


# Export convenience functions
react_flow = ReactFlow.create
background = Background.create
controls = Controls.create
mini_map = MiniMap.create
panel = Panel.create
