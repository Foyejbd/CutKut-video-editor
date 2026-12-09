package com.winlator;

import android.app.ActivityManager;
import android.content.Context;
import android.os.Handler;
import android.os.Looper;
import android.widget.Toast;

import com.winlator.box64.Box64Preset;
import com.winlator.container.AudioDrivers;
import com.winlator.container.Container;
import com.winlator.container.ContainerManager;
import com.winlator.container.DXWrappers;
import com.winlator.container.GraphicsDrivers;
import com.winlator.core.WineThemeManager;
import com.winlator.xenvironment.RootFS;

import org.json.JSONObject;

/** Creates one conservative first-run container after the Winlator rootfs is ready. */
public final class AutoContainerBootstrap {
    private AutoContainerBootstrap() {}

    public static void ensureDefaultContainer(Context context, Runnable onCreated) {
        Context app = context.getApplicationContext();
        Handler handler = new Handler(Looper.getMainLooper());
        long startedAt = android.os.SystemClock.elapsedRealtime();
        Runnable[] task = new Runnable[1];
        task[0] = () -> {
            if (!RootFS.find(app).isValid()) {
                if (android.os.SystemClock.elapsedRealtime() - startedAt < 10 * 60 * 1000L) {
                    handler.postDelayed(task[0], 2500);
                } else {
                    Toast.makeText(app, "gsmDos: system files are not ready. Open the app again after installation finishes.", Toast.LENGTH_LONG).show();
                }
                return;
            }

            ContainerManager manager = new ContainerManager(app);
            if (!manager.getContainers().isEmpty()) {
                if (onCreated != null) onCreated.run();
                return;
            }

            try {
                JSONObject data = new JSONObject();
                ActivityManager.MemoryInfo memory = new ActivityManager.MemoryInfo();
                ((ActivityManager)app.getSystemService(Context.ACTIVITY_SERVICE)).getMemoryInfo(memory);
                long memoryGb = memory.totalMem / (1024L * 1024L * 1024L);
                data.put("name", "gsmDos - Auto");
                data.put("screenSize", memoryGb >= 6 ? Container.DEFAULT_SCREEN_SIZE : "960x540");
                data.put("envVars", Container.DEFAULT_ENV_VARS);
                data.put("cpuList", Container.getFallbackCPUList());
                data.put("cpuListWoW64", Container.getFallbackCPUList());
                data.put("graphicsDriver", GraphicsDrivers.getDefaultDriver(app));
                data.put("dxwrapper", DXWrappers.DXVK);
                data.put("dxwrapperConfig", "");
                data.put("graphicsDriverConfig", "");
                data.put("audioDriver", AudioDrivers.ALSA);
                data.put("audioDriverConfig", "");
                data.put("wincomponents", Container.DEFAULT_WINCOMPONENTS);
                data.put("drives", Container.DEFAULT_DRIVES);
                data.put("hudMode", 0);
                data.put("startupSelection", Container.STARTUP_SELECTION_ESSENTIAL);
                data.put("box64Preset", Box64Preset.DEFAULT);
                data.put("desktopTheme", WineThemeManager.DEFAULT_DESKTOP_THEME);
                manager.createContainerAsync(data, created -> {
                    if (created != null) {
                        Toast.makeText(app, "gsmDos created your device-configured Windows container.", Toast.LENGTH_LONG).show();
                        if (onCreated != null) onCreated.run();
                    } else {
                        Toast.makeText(app, "Automatic container creation failed. Check free storage and try Add Container.", Toast.LENGTH_LONG).show();
                    }
                });
            } catch (Exception error) {
                Toast.makeText(app, "Automatic container setup failed: " + error.getMessage(), Toast.LENGTH_LONG).show();
            }
        };
        handler.post(task[0]);
    }
}
