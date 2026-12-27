package io.github.myfitnessapp33.app;

import android.app.Notification;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/** The rest is over: buzz (channel rest-2) and, when the phone is locked or its screen is off, open RestActivity over the lock screen. */
public class RestReceiver extends BroadcastReceiver {

    @Override
    public void onReceive(Context c, Intent in) {
        int flags = PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE;
        Intent open = new Intent(c, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        Notification.Builder b = new Notification.Builder(c, "rest-2")
            .setSmallIcon(R.drawable.ic_stat_rest)
            .setColor(0xFF1E4ED8)
            .setContentTitle(in.getStringExtra("title"))
            .setContentText(in.getStringExtra("body"))
            .setCategory(Notification.CATEGORY_ALARM)
            .setVisibility(Notification.VISIBILITY_PUBLIC)
            .setAutoCancel(true)
            .setContentIntent(PendingIntent.getActivity(c, 11, open, flags));
        // With the app itself on the screen, the page fills the screen instead (tools/build_www.py).
        if (in.getBooleanExtra("full", true) && !MainActivity.shown) {
            Intent full = new Intent(c, RestActivity.class).putExtras(in).putExtra("at", System.currentTimeMillis()).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            b.setFullScreenIntent(PendingIntent.getActivity(c, 12, full, flags), true);
        }
        c.getSystemService(NotificationManager.class).cancel(RestPlugin.LEFT_ID);
        c.getSystemService(NotificationManager.class).notify(RestPlugin.ID, b.build());
    }
}
