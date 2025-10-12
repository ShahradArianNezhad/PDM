from textual.app import App, ComposeResult
from textual.containers import HorizontalGroup, VerticalScroll
from textual.widgets import Button, Digits, Footer, Header,Label
from textual.reactive import reactive
from time import monotonic


class ContentDisplay(HorizontalGroup):
    def compose(self)->ComposeResult:
        yield Label("123",id="a")
        yield Label("asd",id="b")
        yield Label("abc",id="c")

class Download(HorizontalGroup):

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "start":
            self.add_class("started")
        elif event.button.id == "stop":
            self.remove_class("started")

    def compose(self) -> ComposeResult:
        yield Button("Start", id="start", variant="success")
        yield Button("Stop", id="stop")
        yield Button("Delete", id="delete",variant="error")
        yield ContentDisplay()


class DownloaderApp(App):

    CSS_PATH="test.tcss"
    BINDINGS = [("d", "toggle_dark", "Toggle dark mode")]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Footer()
        yield VerticalScroll(Download(),Download(),Download())

    def action_toggle_dark(self) -> None:
        self.theme = (
            "textual-dark" if self.theme == "textual-light" else "textual-light"
        )


if __name__ == "__main__":
    app = DownloaderApp()
    app.run()
