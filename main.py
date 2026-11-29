from datetime import datetime
from urllib.parse import quote_plus

from kivy.app import App
from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView

try:
    from plyer import tts
except Exception:
    tts = None

try:
    from jnius import autoclass
    from android import activity
    ANDROID = True
except Exception:
    ANDROID = False


class JarvisApp(App):
    SPEECH_REQUEST_CODE = 7101

    def build(self):
        self.title = "JARVIS AI"
        self.blue = get_color_from_hex("#16C7FF")
        self.root_box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))

        self.root_box.add_widget(Label(
            text="[b]J.A.R.V.I.S[/b]\n[color=16C7FF]VOICE COMMAND SYSTEM[/color]",
            markup=True, font_size="25sp", size_hint_y=None, height=dp(82)
        ))
        self.status = Label(
            text="SYSTEM ONLINE  •  TAP MIC TO SPEAK",
            color=self.blue, font_size="12sp", size_hint_y=None, height=dp(28)
        )
        self.root_box.add_widget(self.status)

        scroll = ScrollView()
        self.log = Label(
            text="[color=16C7FF]JARVIS:[/color] Good evening. Tap the microphone and speak a command.\n",
            markup=True, size_hint_y=None, halign="left", valign="top", font_size="15sp"
        )
        self.log.bind(texture_size=lambda obj, val: setattr(obj, "height", val[1]))
        scroll.add_widget(self.log)
        self.root_box.add_widget(scroll)

        self.command = TextInput(
            hint_text="Or type a command…",
            multiline=False, size_hint_y=None, height=dp(52),
            background_color=get_color_from_hex("#10263A"),
            foreground_color=(1, 1, 1, 1), cursor_color=self.blue,
            hint_text_color=(0.6, 0.75, 0.85, 1), padding=[dp(12), dp(14)]
        )
        self.command.bind(on_text_validate=lambda *_: self.run_command())
        self.root_box.add_widget(self.command)

        buttons = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(8))
        mic = Button(text="🎙  SPEAK", background_normal="",
                     background_color=self.blue, color=(0.02, 0.07, 0.12, 1), bold=True)
        mic.bind(on_release=lambda *_: self.start_voice_input())
        send = Button(text="EXECUTE", background_normal="",
                      background_color=get_color_from_hex("#176087"), bold=True)
        send.bind(on_release=lambda *_: self.run_command())
        buttons.add_widget(mic)
        buttons.add_widget(send)
        self.root_box.add_widget(buttons)

        self.root_box.add_widget(Label(
            text="VOICE INPUT USES YOUR ANDROID SPEECH SERVICE",
            color=(0.35, 0.65, 0.78, 1), font_size="10sp",
            size_hint_y=None, height=dp(22)
        ))

        if ANDROID:
            try:
                activity.bind(on_activity_result=self.on_activity_result)
            except Exception:
                pass
        return self.root_box

    def say(self, message, speak=True):
        self.log.text += f"\n[color=16C7FF]JARVIS:[/color] {message}\n"
        if speak and tts:
            try:
                tts.speak(message)
            except Exception:
                pass

    def start_voice_input(self):
        if not ANDROID:
            self.say("Voice input is available in the installed Android app.")
            return
        try:
            Intent = autoclass("android.content.Intent")
            RecognizerIntent = autoclass("android.speech.RecognizerIntent")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,
                           RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Speak your command")
            intent.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
            PythonActivity.mActivity.startActivityForResult(
                intent, self.SPEECH_REQUEST_CODE
            )
            self.status.text = "LISTENING  •  SPEAK NOW"
        except Exception as exc:
            self.status.text = "VOICE INPUT UNAVAILABLE"
            self.say("I could not start Android speech recognition. Check that a speech service is installed.")

    def on_activity_result(self, request_code, result_code, intent):
        if request_code != self.SPEECH_REQUEST_CODE or intent is None:
            self.status.text = "READY FOR COMMAND"
            return
        try:
            Activity = autoclass("android.app.Activity")
            RecognizerIntent = autoclass("android.speech.RecognizerIntent")
            if result_code == Activity.RESULT_OK:
                results = intent.getStringArrayListExtra(
                    RecognizerIntent.EXTRA_RESULTS
                )
                if results and results.size() > 0:
                    self.command.text = str(results.get(0))
                    self.status.text = "VOICE COMMAND RECEIVED"
                    self.run_command()
                else:
                    self.status.text = "NO SPEECH DETECTED"
            else:
                self.status.text = "READY FOR COMMAND"
        except Exception:
            self.status.text = "VOICE RESULT ERROR"

    def launch(self, action, uri=None, package=None):
        if not ANDROID:
            self.say("This action works on an Android device.")
            return
        try:
            Intent = autoclass("android.content.Intent")
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            intent = Intent(action)
            if uri:
                Uri = autoclass("android.net.Uri")
                intent.setData(Uri.parse(uri))
            if package:
                intent.setPackage(package)
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            PythonActivity.mActivity.startActivity(intent)
        except Exception:
            self.say("I could not open that app or action. Check that the app is installed.")

    def run_command(self):
        raw = self.command.text.strip()
        self.command.text = ""
        if not raw:
            return
        self.log.text += f"\n[color=FFFFFF]YOU:[/color] {raw}\n"
        c = raw.lower().strip()

        if c in ("hello", "hi", "hey jarvis"):
            self.say("Hello. JARVIS systems are online.")
        elif "time" in c:
            self.say("The time is " + datetime.now().strftime("%I:%M %p"))
        elif "date" in c:
            self.say("Today is " + datetime.now().strftime("%A, %d %B %Y"))
        elif c.startswith("search "):
            query = raw[7:].strip()
            if query:
                self.say("Searching the web.")
                self.launch("android.intent.action.VIEW",
                            "https://www.google.com/search?q=" + quote_plus(query))
        elif c in ("open youtube", "youtube"):
            self.say("Opening YouTube.")
            self.launch("android.intent.action.VIEW", "https://www.youtube.com")
        elif c in ("open google", "google"):
            self.say("Opening Google.")
            self.launch("android.intent.action.VIEW", "https://www.google.com")
        elif c in ("open whatsapp", "whatsapp"):
            self.say("Opening WhatsApp.")
            self.launch("android.intent.action.MAIN", package="com.whatsapp")
        elif c.startswith("call "):
            number = raw[5:].strip()
            self.say("Opening the dialer. Check the number and press call.")
            self.launch("android.intent.action.DIAL", "tel:" + number)
        elif c.startswith("email "):
            address = raw[6:].strip()
            self.say("Opening your email app.")
            self.launch("android.intent.action.SENDTO", "mailto:" + address)
        elif c.startswith("open website "):
            site = raw[13:].strip()
            if site and "." in site and " " not in site:
                if not site.startswith(("http://", "https://")):
                    site = "https://" + site
                self.say("Opening website.")
                self.launch("android.intent.action.VIEW", site)
            else:
                self.say("Please say a valid website, such as example.com.")
        elif c in ("help", "commands"):
            self.say("Say: what time is it, today's date, open YouTube, open WhatsApp, search space news, call 9876543210, email name@example.com, or open website example.com.")
        else:
            self.say("I do not know that command yet. Say help to hear supported commands.")

    def on_stop(self):
        if ANDROID:
            try:
                activity.unbind(on_activity_result=self.on_activity_result)
            except Exception:
                pass


if __name__ == "__main__":
    JarvisApp().run()
