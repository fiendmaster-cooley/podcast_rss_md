import typer

from .podcast_rss_md import main

app = typer.Typer()
app.command()(main)


def main():
    return app()
