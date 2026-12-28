package com.nfsmw.androidevolved;

import android.app.Activity;
import android.os.Bundle;
import android.view.View;

/** CI only (never in the patch): the SimGamelabs touch layout on its own, without the game. */
public final class PreviewActivity extends Activity {
    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_FULLSCREEN);
        RacingControlsView controls = new RacingControlsView(this, (scan, down) -> {}, () -> {}, () -> {});
        controls.setBackgroundColor(0xFF22262E);
        controls.setGameMode(true);
        setContentView(controls);
    }
}
