package tw.thomas.calc;

import android.content.ComponentName;
import android.content.Context;
import android.content.pm.PackageManager;

/**
 * The launcher icon follows the chosen colour theme. The manifest declares one launcher alias of
 * MainActivity per theme, each with that theme's icon; exactly one of them is enabled at a time.
 *
 * It follows the theme picked in Settings, not the automatic switch to Obsidian in dark mode:
 * some launchers (Pixel's among them) remove the home-screen icon when its alias is switched off,
 * which must not happen every evening.
 */
final class Icons {
    static final String[] IDS = {"cream", "obsidian", "mint", "sakura", "sky"};

    private static ComponentName alias(Context c, String id) {
        return new ComponentName(c, "tw.thomas.calc.Icon" + Character.toUpperCase(id.charAt(0)) + id.substring(1));
    }

    /** Switch the launcher icon to the theme's; does nothing if it already is. Call when leaving the app. */
    static void apply(Context c, String themeId) {
        String want = "cream";
        for (String id : IDS) if (id.equals(themeId)) want = id;
        PackageManager pm = c.getPackageManager();
        try {
            if (enabled(pm, c, want)) return;
            // turn the new one on before the old one off, so there is always a launcher entry
            pm.setComponentEnabledSetting(alias(c, want), PackageManager.COMPONENT_ENABLED_STATE_ENABLED, PackageManager.DONT_KILL_APP);
            for (String id : IDS)
                if (!id.equals(want) && enabled(pm, c, id))
                    pm.setComponentEnabledSetting(alias(c, id), PackageManager.COMPONENT_ENABLED_STATE_DISABLED, PackageManager.DONT_KILL_APP);
        } catch (Exception e) { /* keep whatever icon there is */ }
    }

    private static boolean enabled(PackageManager pm, Context c, String id) {
        int s = pm.getComponentEnabledSetting(alias(c, id));
        if (s == PackageManager.COMPONENT_ENABLED_STATE_DEFAULT) return id.equals("cream");   // the manifest enables cream only
        return s == PackageManager.COMPONENT_ENABLED_STATE_ENABLED;
    }
}
