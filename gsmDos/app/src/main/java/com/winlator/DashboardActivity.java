package com.winlator;

import android.app.Activity;
import android.app.ActivityManager;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.Locale;

public class DashboardActivity extends Activity {
    private int bg = Color.rgb(10, 15, 25);
    private int card = Color.rgb(22, 31, 47);
    private int white = Color.rgb(241, 246, 255);
    private int muted = Color.rgb(151, 166, 190);
    private int accent = Color.rgb(54, 214, 177);

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(bg);
        getWindow().setNavigationBarColor(bg);
        getWindow().getDecorView().setSystemUiVisibility(0);
        render();
    }

    private TextView text(String value, int size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(value);
        t.setTextSize(size);
        t.setTextColor(color);
        if (bold) t.setTypeface(null, 1);
        return t;
    }

    private void render() {
        ScrollView scroll = new ScrollView(this);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(22), dp(28), dp(22), dp(24));
        root.setBackgroundColor(bg);
        scroll.setFillViewport(true);
        scroll.addView(root);

        root.addView(text("gsmDos", 34, white, true));
        TextView tagline = text("WINDOWS APPS ON ANDROID", 11, accent, true);
        root.addView(tagline);
        TextView intro = text("Your Windows workspace, configured for this phone.", 15, muted, false);
        LinearLayout.LayoutParams introLp = params(-1, -2);
        introLp.topMargin = dp(8);
        introLp.bottomMargin = dp(20);
        root.addView(intro, introLp);

        addSection(root, "DEVICE AUTO CONFIGURATION");
        addPanel(root, deviceSummary(), "AUTO PROFILE  •  DETECTED FROM THIS DEVICE");
        addSection(root, "YOUR WORKSPACE");
        addAction(root, "My Windows Apps", "Installers, shortcuts and recently used apps", R.id.menu_item_shortcuts);
        addAction(root, "Desktop & Containers", "Open Windows desktops and manage sessions", R.id.menu_item_containers);
        addAction(root, "Settings", "Advanced graphics, audio, input and runtime options", R.id.menu_item_settings);

        addSection(root, "SUPPORT");
        addExternal(root, "Website  •  technofayez.com", "https://technofayez.com");
        addExternal(root, "Telegram  •  @technofayezbd", "https://t.me/technofayezbd");
        TextView foot = text("gsmDos uses the Winlator runtime. Windows application compatibility depends on the app, CPU translation, graphics driver and device memory.", 11, muted, false);
        LinearLayout.LayoutParams footLp = params(-1, -2);
        footLp.topMargin = dp(18);
        root.addView(foot, footLp);
        setContentView(scroll);
    }

    private String deviceSummary() {
        String model = Build.MANUFACTURER + " " + Build.MODEL;
        String hardware = (Build.HARDWARE + " " + Build.BOARD + " " +
                (Build.VERSION.SDK_INT >= 31 ? Build.SOC_MODEL : "")).toLowerCase(Locale.ROOT);
        String gpu;
        if (hardware.contains("adreno") || hardware.contains("qcom") || hardware.contains("qualcomm")) {
            gpu = "Adreno detected • Turnip preferred when compatible";
        } else if (hardware.contains("mali") || hardware.contains("mt") || hardware.contains("mediatek")) {
            gpu = "Mali / MediaTek detected • Vortek or VirGL profile";
        } else {
            gpu = "GPU not identified from system properties • safe compatibility profile";
        }

        ActivityManager.MemoryInfo memory = new ActivityManager.MemoryInfo();
        ((ActivityManager)getSystemService(ACTIVITY_SERVICE)).getMemoryInfo(memory);
        long totalGb = Math.max(1, memory.totalMem / (1024L * 1024L * 1024L));
        String ramProfile = totalGb >= 8 ? "Balanced • 8 GB+ memory profile"
                : totalGb >= 6 ? "Balanced • 6 GB memory profile"
                : totalGb >= 4 ? "Performance • 4 GB memory profile"
                : "Low-memory • reduced graphics profile";
        String abi = Build.SUPPORTED_ABIS.length > 0 ? Build.SUPPORTED_ABIS[0] : "Unknown";
        return model + "\nAndroid " + Build.VERSION.RELEASE + "  •  " + abi
                + "\nRAM: about " + totalGb + " GB  •  " + ramProfile
                + "\n" + gpu
                + "\nRecommended defaults are detected automatically. Change advanced options in Settings.";
    }

    private void addSection(LinearLayout root, String title) {
        TextView t = text(title, 11, accent, true);
        LinearLayout.LayoutParams lp = params(-1, -2);
        lp.topMargin = dp(22);
        lp.bottomMargin = dp(9);
        root.addView(t, lp);
    }

    private void addPanel(LinearLayout root, String body, String caption) {
        LinearLayout box = panel();
        box.addView(text(caption, 10, accent, true));
        TextView details = text(body, 13, white, false);
        details.setLineSpacing(dp(3), 1f);
        LinearLayout.LayoutParams lp = params(-1, -2);
        lp.topMargin = dp(10);
        box.addView(details, lp);
        root.addView(box, params(-1, -2));
    }

    private void addAction(LinearLayout root, String title, String sub, int menuId) {
        LinearLayout box = panel();
        box.setClickable(true);
        box.setFocusable(true);
        box.addView(text(title, 17, white, true));
        TextView desc = text(sub, 12, muted, false);
        LinearLayout.LayoutParams lp = params(-1, -2);
        lp.topMargin = dp(5);
        box.addView(desc, lp);
        TextView arrow = text("OPEN  →", 10, accent, true);
        lp = params(-1, -2);
        lp.topMargin = dp(12);
        box.addView(arrow, lp);
        box.setOnClickListener(v -> openWinlator(menuId));
        LinearLayout.LayoutParams outer = params(-1, -2);
        outer.bottomMargin = dp(9);
        root.addView(box, outer);
    }

    private void addExternal(LinearLayout root, String title, String url) {
        LinearLayout box = panel();
        box.setClickable(true);
        box.setFocusable(true);
        box.addView(text(title, 15, white, true));
        box.setOnClickListener(v -> {
            try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url))); }
            catch (Exception ignored) { }
        });
        LinearLayout.LayoutParams lp = params(-1, -2);
        lp.bottomMargin = dp(8);
        root.addView(box, lp);
    }

    private LinearLayout panel() {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dp(16), dp(15), dp(16), dp(15));
        box.setBackgroundColor(card);
        return box;
    }

    private void openWinlator(int menuId) {
        Intent intent = new Intent(this, MainActivity.class);
        intent.putExtra("selected_menu_item_id", menuId);
        startActivity(intent);
    }

    private LinearLayout.LayoutParams params(int w, int h) {
        return new LinearLayout.LayoutParams(w, h);
    }

    private int dp(int v) {
        return (int)(v * getResources().getDisplayMetrics().density + 0.5f);
    }
}
