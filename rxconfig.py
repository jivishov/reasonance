import os
import reflex as rx
from reflex.plugins.sitemap import SitemapPlugin

config = rx.Config(
    app_name="llm_convergence",
    show_built_with_reflex=False,
    env=rx.Env.PROD if os.getenv("REFLEX_ENV", "prod").lower() == "prod" else rx.Env.DEV,
    plugins=[
        SitemapPlugin(),
        rx.plugins.RadixThemesPlugin(
            theme=rx.theme(
                appearance="dark",
                has_background=True,
                radius="large",
                accent_color="amber",
                gray_color="slate",
                scaling="100%",
            )
        ),
    ],
)
