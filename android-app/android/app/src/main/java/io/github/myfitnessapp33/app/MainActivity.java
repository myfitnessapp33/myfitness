package io.github.myfitnessapp33.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.ContentResolver;
import android.media.AudioAttributes;
import android.net.Uri;
import android.os.Bundle;
import androidx.activity.EdgeToEdge;
import com.getcapacitor.BridgeActivity;
import java.util.Locale;

public class MainActivity extends BridgeActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        restChannel();
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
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
    }
}
