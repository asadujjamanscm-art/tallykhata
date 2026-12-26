package com.salamtraders.cashkyc;

import android.os.Bundle;
import android.webkit.WebView;

import androidx.activity.OnBackPressedCallback;

import com.getcapacitor.BridgeActivity;

/* Standalone TallyKhata entry activity. Same class name as in Business
 * Tools (the rest of the dex set is carried over unchanged); only the
 * back behaviour differs: inner khata screens walk WebView history back
 * to the khata root, and one back press at the root exits/minimizes the
 * app like a normal single-purpose app (no dashboard to return to, no
 * double-back toast). */
public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                WebView webView = getBridge() != null ? getBridge().getWebView() : null;
                if (webView != null && webView.canGoBack()) {
                    webView.goBack();
                    return;
                }
                moveTaskToBack(true);
            }
        });
    }
}
