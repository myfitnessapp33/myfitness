package io.github.myfitnessapp33.app;

import android.app.AlarmManager;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

/** The rest timer's alarm: RestReceiver runs at the end time, also with the screen off. Texts come from src/native.js. */
@CapacitorPlugin(name = "Rest")
public class RestPlugin extends Plugin {

    static final int ID = 1;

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
        }
        call.resolve();
    }

    @PluginMethod
    public void stop(PluginCall call) {
        clear(getContext());
        call.resolve();
    }

    private void clear(Context c) {
        c.getSystemService(AlarmManager.class).cancel(alarm(c, new Intent(c, RestReceiver.class)));
        c.getSystemService(NotificationManager.class).cancel(ID); // also stops the buzzing
        RestActivity.close();
    }
}
