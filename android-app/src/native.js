// The Android side of My Fitness: Google sign-in, the rest timer's buzz and saving the backup file.
// Bundled into www/native.js, loaded before adapter.js, which uses window.__mfNative when it exists.
import { FirebaseAuthentication } from "@capacitor-firebase/authentication";
import { LocalNotifications } from "@capacitor/local-notifications";
import { Filesystem, Directory, Encoding } from "@capacitor/filesystem";
import { Share } from "@capacitor/share";

const DA = (() => { try { return localStorage.getItem("liftlog-lang-v1") === "da"; } catch (e) { return false; } })();
const T = (en, da) => (DA ? da : en);
const REST_ID = 1, CHANNEL = "rest-1";

/* Rest timer: one notification planned at the end time, on a channel that vibrates and plays a silent sound.
   Android delivers it with the screen off. Calls run one after another, so a quick Stop can't lose to a slow Start. */
let queue = Promise.resolve();
const next = (f) => (queue = queue.then(f).catch((e) => { console.warn("rest timer", e); }));
let ready = null;
function channel() {
  return ready || (ready = LocalNotifications.createChannel({
    id: CHANNEL, name: T("Rest timer", "Pausetimer"), description: T("Buzzes when your rest is over", "Vibrerer, når din pause er slut"),
    importance: 4, visibility: 1, vibration: true, sound: "silence.wav"
  }));
}
const cancel = () => LocalNotifications.cancel({ notifications: [{ id: REST_ID }] });
const rest = {
  start(endMs) {
    next(async () => {
      await channel(); await cancel();
      if (endMs - Date.now() < 500) return;
      await LocalNotifications.schedule({ notifications: [{
        id: REST_ID, channelId: CHANNEL, title: T("Next set!", "Næste sæt!"), body: T("Your rest is over.", "Din pause er slut."),
        schedule: { at: new Date(endMs), allowWhileIdle: true }
      }] });
    });
  },
  stop() {
    next(async () => { await cancel(); await LocalNotifications.removeDeliveredNotifications({ notifications: [{ id: REST_ID, title: "", body: "" }] }); });
  }
};

window.__mfNative = {
  rest,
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
