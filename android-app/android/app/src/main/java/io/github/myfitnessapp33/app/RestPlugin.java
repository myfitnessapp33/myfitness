package io.github.myfitnessapp33.app;

import android.app.AlarmManager;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import android.os.SystemClock;
import android.util.Log;
import android.widget.RemoteViews;
import androidx.core.app.NotificationCompat;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.time.Instant;

/** The rest timer's alarm: RestReceiver runs at the end time, also with the screen off. Texts come from src/native.js. */
@CapacitorPlugin(name = "Rest")
public class RestPlugin extends Plugin {

    static final int ID = 1;      // "Next set!"
    static final int LEFT_ID = 2; // the time left, while the rest runs

    private static PendingIntent alarm(Context c, Intent i) {
        return PendingIntent.getBroadcast(c, ID, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    @PluginMethod
    public void start(PluginCall call) {
        Context c = getContext();
        clear(c);
        long end = call.getData().optLong("end", 0);
        if (end - System.currentTimeMillis() >= 500) {
            Intent i = new Intent(c, RestReceiver.class);
            for (String k : new String[] { "title", "body", "ok", "open" }) i.putExtra(k, call.getString(k, ""));
            i.putExtra("full", call.getBoolean("full", true));
            AlarmManager am = c.getSystemService(AlarmManager.class);
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.S || am.canScheduleExactAlarms()) {
                am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, end, alarm(c, i));
            } else {
                am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, end, alarm(c, i));
            }
            try {
                showLeft(c, call, end);
            } catch (RuntimeException e) {
                Log.w("RestPlugin", "no countdown", e); // the alarm is already set: the rest still ends with "Next set!"
            }
        }
        call.resolve();
    }

    @PluginMethod
    public void stop(PluginCall call) {
        clear(getContext());
        call.resolve();
    }

    /**
     * The time left, on the lock screen and at the top of the screen. Android counts it down itself, so the app doesn't have to run.
     * Android 17: MetricStyle, the countdown as a big number, as a Live Update (first on the lock screen, also in the status bar).
     * Older: our own layout with a big countdown (Live Updates allow no layouts, and their countdown is tiny there).
     */
    private void showLeft(Context c, PluginCall call, long end) {
        Intent open = new Intent(c, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        NotificationCompat.Builder b = new NotificationCompat.Builder(c, "rest-left")
            .setSmallIcon(R.drawable.ic_stat_rest)
            .setColor(0xFF1E4ED8)
            .setContentTitle("My Fitness")
            .setCategory(NotificationCompat.CATEGORY_STOPWATCH)
            .setVisibility(NotificationCompat.VISIBILITY_PUBLIC)
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .setShowWhen(false)
            .setTimeoutAfter(end - System.currentTimeMillis() + 60000) // never left behind if the alarm doesn't come
            .setContentIntent(PendingIntent.getActivity(c, 13, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE));
        if (Build.VERSION.SDK_INT >= 37) {
            b.setStyle(
                new NotificationCompat.MetricStyle()
                    .addMetric(
                        new NotificationCompat.Metric(
                            NotificationCompat.Metric.TimeDifference.forTimer(Instant.ofEpochMilli(end), NotificationCompat.Metric.TimeDifference.FORMAT_CHRONOMETER),
                            call.getString("leftTitle", "") // may not be empty: Android 17 throws
                        )
                    )
                    .setCriticalMetric(0)
            ).setRequestPromotedOngoing(true);
        } else {
            RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.rest_left);
            v.setChronometer(R.id.left, SystemClock.elapsedRealtime() + end - System.currentTimeMillis(), null, true);
            v.setChronometerCountDown(R.id.left, true);
            v.setTextViewText(R.id.label, call.getString("leftTitle", ""));
            b.setStyle(new NotificationCompat.DecoratedCustomViewStyle()).setCustomContentView(v);
        }
        c.getSystemService(NotificationManager.class).notify(LEFT_ID, b.build());
    }

    private void clear(Context c) {
        c.getSystemService(AlarmManager.class).cancel(alarm(c, new Intent(c, RestReceiver.class)));
        c.getSystemService(NotificationManager.class).cancel(ID); // also stops the buzzing
        c.getSystemService(NotificationManager.class).cancel(LEFT_ID);
        RestActivity.close();
    }
}
