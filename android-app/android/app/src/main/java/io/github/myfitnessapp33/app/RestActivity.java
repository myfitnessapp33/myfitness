package io.github.myfitnessapp33.app;

import android.app.Activity;
import android.app.KeyguardManager;
import android.app.NotificationManager;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.Chronometer;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.lang.ref.WeakReference;

/** "Next set!" over the whole screen, also on a locked phone. Shows nothing personal. Closes by itself after a minute. */
public class RestActivity extends Activity {

    private static final int GREEN = 0xFF17713F;
    private static WeakReference<RestActivity> open = new WeakReference<>(null);
    private final Handler handler = new Handler(Looper.getMainLooper());

    static void close() {
        RestActivity a = open.get();
        if (a != null) a.runOnUiThread(a::finish);
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        open = new WeakReference<>(this);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O_MR1) {
            setShowWhenLocked(true);
            setTurnScreenOn(true);
        } else {
            getWindow().addFlags(WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED | WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON);
        }
        Intent in = getIntent();
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setGravity(Gravity.CENTER);
        box.setBackgroundColor(GREEN);
        box.setPadding(dp(24), dp(48), dp(24), dp(48));

        TextView title = text(in.getStringExtra("title"), 60);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        box.addView(title);
        box.addView(text(in.getStringExtra("body"), 22));

        long since = Math.max(0, System.currentTimeMillis() - in.getLongExtra("at", System.currentTimeMillis()));
        Chronometer over = new Chronometer(this);
        over.setBase(SystemClock.elapsedRealtime() - since);
        over.setFormat("+%s");
        over.setTextColor(Color.WHITE);
        over.setTextSize(34);
        over.setGravity(Gravity.CENTER);
        over.setPadding(0, dp(20), 0, dp(36));
        over.start();
        box.addView(over);

        box.addView(button(in.getStringExtra("ok"), true, v -> done()));
        box.addView(button(in.getStringExtra("open"), false, v -> openApp()));
        setContentView(box);
        handler.postDelayed(this::finish, Math.max(1000, 60000 - since));
    }

    private void done() {
        getSystemService(NotificationManager.class).cancel(RestPlugin.ID);
        finish();
    }

    private void openApp() {
        getSystemService(NotificationManager.class).cancel(RestPlugin.ID);
        KeyguardManager k = getSystemService(KeyguardManager.class);
        if (!k.isKeyguardLocked()) {
            showApp();
            return;
        }
        k.requestDismissKeyguard(this, new KeyguardManager.KeyguardDismissCallback() {
            @Override
            public void onDismissSucceeded() {
                showApp();
            }
        });
    }

    private void showApp() {
        startActivity(new Intent(this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        finish();
    }

    @Override
    protected void onDestroy() {
        handler.removeCallbacksAndMessages(null);
        if (open.get() == this) open.clear();
        super.onDestroy();
    }

    private int dp(int v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }

    private TextView text(String s, int size) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextColor(Color.WHITE);
        t.setTextSize(size);
        t.setGravity(Gravity.CENTER);
        return t;
    }

    private Button button(String s, boolean main, View.OnClickListener f) {
        Button b = new Button(this);
        GradientDrawable g = new GradientDrawable();
        g.setCornerRadius(dp(12));
        g.setColor(main ? Color.WHITE : GREEN);
        g.setStroke(dp(2), Color.WHITE);
        b.setBackground(g);
        b.setText(s);
        b.setAllCaps(false);
        b.setTextSize(20);
        b.setTextColor(main ? GREEN : Color.WHITE);
        b.setOnClickListener(f);
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(dp(240), dp(60));
        p.topMargin = dp(14);
        b.setLayoutParams(p);
        return b;
    }
}
