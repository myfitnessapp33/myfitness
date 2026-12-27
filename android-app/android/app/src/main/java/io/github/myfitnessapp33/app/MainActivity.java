package io.github.myfitnessapp33.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.ContentResolver;
import android.media.AudioAttributes;
import android.net.Uri;
import android.os.Bundle;
import android.os.Environment;
import androidx.activity.EdgeToEdge;
import androidx.activity.OnBackPressedCallback;
import com.getcapacitor.BridgeActivity;
import java.io.File;
import java.util.Locale;

public class MainActivity extends BridgeActivity {

    /** Is the app itself on the screen? Then the page shows "Next set!" and RestReceiver doesn't open RestActivity. */
    static volatile boolean shown = false;

    @Override
    public void onResume() {
        super.onResume();
        shown = true;
    }

    @Override
    public void onPause() {
        shown = false;
        super.onPause();
    }

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        restChannel();
        registerPlugin(RestPlugin.class);
        registerPlugin(LabelPlugin.class);
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        dropOldLabelPhotos();
        backButton();
    }

    /** Back closes an open box or the menu, then goes to the home screen, and leaves the app from there (window.__mfBack in index.html). */
    private void backButton() {
        getOnBackPressedDispatcher().addCallback(
            this,
            new OnBackPressedCallback(true) {
                @Override
                public void handleOnBackPressed() {
                    bridge.getWebView().evaluateJavascript("!!(window.__mfBack&&window.__mfBack())", (done) -> {
                        if (!"true".equals(done)) moveTaskToBack(true);
                    });
                }
            }
        );
    }

    /** Photos taken with "Scan label" are only read once. Capacitor leaves them in the app's own folder: remove those older than an hour. */
    private void dropOldLabelPhotos() {
        File dir = getExternalFilesDir(Environment.DIRECTORY_PICTURES);
        File[] all = dir == null ? null : dir.listFiles((d, name) -> name.startsWith("JPEG_"));
        if (all == null) return;
        for (File f : all) if (System.currentTimeMillis() - f.lastModified() > 3600000L) f.delete();
    }

    /**
     * The rest timer's channel, used by src/native.js. Made here because the notifications plugin can only turn vibration on or off,
     * which gives one short buzz: too little for a phone in a pocket. Eight long buzzes, about 9 seconds; removing the notification stops them.
     * Alarm usage, so the phone treats it like a timer. The sound is a silent file.
     * Android never changes the vibration of a channel that exists: a new pattern needs a new id (rest-3), here and in native.js.
     */
    private void restChannel() {
        boolean da = "da".equals(Locale.getDefault().getLanguage());
        NotificationManager nm = getSystemService(NotificationManager.class);
        nm.deleteNotificationChannel("rest-1");
        NotificationChannel c = new NotificationChannel("rest-2", da ? "Pausetimer" : "Rest timer", NotificationManager.IMPORTANCE_HIGH);
        c.setDescription(da ? "Vibrerer, når din pause er slut" : "Buzzes when your rest is over");
        c.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);
        c.enableVibration(true);
        c.setVibrationPattern(new long[] { 0, 800, 400, 800, 400, 800, 400, 800, 400, 800, 400, 800, 400, 800, 400, 800 });
        c.setSound(
            Uri.parse(ContentResolver.SCHEME_ANDROID_RESOURCE + "://" + getPackageName() + "/raw/silence"),
            new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()
        );
        nm.createNotificationChannel(c);

        // The time left: no sound, no vibration, but not a "silent" channel, because phones can hide those on the lock screen.
        NotificationChannel left = new NotificationChannel("rest-left", da ? "Tid tilbage af pausen" : "Rest time left", NotificationManager.IMPORTANCE_DEFAULT);
        left.setDescription(da ? "Viser nedtællingen på låseskærmen" : "Shows the countdown on the lock screen");
        left.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);
        left.setSound(null, null);
        left.enableVibration(false);
        left.setShowBadge(false);
        nm.createNotificationChannel(left);
    }
}
