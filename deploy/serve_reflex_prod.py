"""Start the pinned Reflex 0.9 production app from a prebuilt frontend."""

from __future__ import annotations

import os

from reflex import constants
from reflex.config import get_config
from reflex.environment import environment
from reflex.reflex import _skip_compile
from reflex.utils import exec as reflex_exec


def main() -> None:
    """Run Reflex on Fly's single public service port."""
    host = os.environ.get("REFLEX_HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "3000"))

    config = get_config()
    config._set_persistent(
        frontend_port=port,
        backend_port=port,
        backend_host=host,
    )

    environment.REFLEX_ENV_MODE.set(constants.Env.PROD)
    environment.REFLEX_BACKEND_ONLY.set(False)
    environment.REFLEX_FRONTEND_ONLY.set(False)
    environment.REFLEX_COMPILE_CONTEXT.set(constants.CompileContext.RUN)

    _skip_compile()
    reflex_exec.notify_app_running()
    reflex_exec.notify_frontend(f"http://{host}:{port}", backend_present=True)
    reflex_exec.run_backend_prod(
        host,
        port,
        config.loglevel.subprocess_level(),
        mount_frontend_compiled_app=True,
    )


if __name__ == "__main__":
    main()
