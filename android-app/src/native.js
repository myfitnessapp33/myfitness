// The Android side of My Fitness: Google sign-in, the rest timer's buzz and saving the backup file.
// Bundled into www/native.js, loaded before adapter.js, which uses window.__mfNative when it exists.
import { FirebaseAuthentication } from "@capacitor-firebase/authentication";
import { registerPlugin } from "@capacitor/core";
import { LocalNotifications } from "@capacitor/local-notifications";
import { Filesystem, Directory, Encoding } from "@capacitor/filesystem";
import { Share } from "@capacitor/share";

const DA = (() => { try { return localStorage.getItem("liftlog-lang-v1") === "da"; } catch (e) { return false; } })();
const T = (en, da) => (DA ? da : en);
/* Rest timer: our own Android code (RestPlugin, RestReceiver, RestActivity). At the end time it buzzes on the channel rest-2
   (MainActivity.java) and fills the screen when the phone is locked. LocalNotifications is only used to ask for the two permissions.
   Calls run one after another, so a quick Stop can't lose to a slow Start. */
const Rest = registerPlugin("Rest");
const Label = registerPlugin("Label");
let queue = Promise.resolve(), asked = false;
const next = (f) => (queue = queue.then(f).catch((e) => { console.warn("rest timer", e); }));
async function allowed() {
  if (asked) return;
  asked = true;
  if ((await LocalNotifications.checkPermissions()).display !== "granted" && (await LocalNotifications.requestPermissions()).display !== "granted") return;
  if ((await LocalNotifications.checkExactNotificationSetting()).exact_alarm !== "granted") await LocalNotifications.changeExactNotificationSetting();
}
const rest = {
  start(end, full) {
    next(async () => {
      try { await allowed(); } catch (e) { console.warn("rest timer", e); }
      await Rest.start({ end, full: full !== false, title: T("Next set!", "Næste sæt!"), body: T("Your rest is over.", "Din pause er slut."), ok: "OK", open: T("Open the app", "Åbn appen"),
        leftTitle: T("Rest", "Pause") });
    });
  },
  stop() { next(() => Rest.stop()); }
};

window.__mfNative = {
  rest,
  /* Scan label: the text on a photo, read by Google's reader on the phone (LabelPlugin) -> [{ t, p }] */
  readText: async (blob) => {
    const url = await new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(r.result); r.onerror = () => rej(r.error); r.readAsDataURL(blob); });
    return (await Label.read({ jpeg: url.slice(url.indexOf(",") + 1) })).lines;
  },
  signIn: async () => {
    const r = await FirebaseAuthentication.signInWithGoogle();
    const t = r && r.credential && r.credential.idToken;
    if (!t) throw new Error("no id token");
    return t;
  },
  signOut: () => FirebaseAuthentication.signOut().catch(() => {}),
  saveFile: async (name, text) => {
    const f = await Filesystem.writeFile({ path: name, data: text, directory: Directory.Cache, encoding: Encoding.UTF8 });
    try { await Share.share({ title: name, files: [f.uri] }); } catch (e) { if (!/cancel/i.test(String(e && e.message))) throw e; }
    return true;
  }
};
