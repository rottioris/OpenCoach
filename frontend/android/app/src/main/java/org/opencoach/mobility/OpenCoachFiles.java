package org.opencoach.mobility;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.print.PrintAttributes;
import android.print.PrintManager;
import android.util.Base64;
import androidx.activity.result.ActivityResult;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.ActivityCallback;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.IOException;
import java.io.OutputStream;
import java.util.concurrent.atomic.AtomicBoolean;

/** Solo la persona usuaria elige el destino. El proceso nunca conserva acceso a él. */
@CapacitorPlugin(name = "OpenCoachFiles")
public class OpenCoachFiles extends Plugin {
    private static final int LIMIT = 4 * 1024 * 1024;
    private final AtomicBoolean active = new AtomicBoolean();

    static boolean valid(String name, String data) {
        return name != null && name.matches("open\\.(ocplan|ocreport|ocbackup|oclink)")
            && data != null && !data.isEmpty() && data.length() <= ((LIMIT + 2) / 3) * 4;
    }

    @PluginMethod
    public void save(PluginCall call) {
        String name = call.getString("name");
        if (!valid(name, call.getString("data"))) {
            call.reject("Revisa el nombre y el tamaño del archivo.");
            return;
        }
        if (!active.compareAndSet(false, true)) {
            call.reject("Ya hay un archivo en curso.");
            return;
        }
        Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT)
            .addCategory(Intent.CATEGORY_OPENABLE)
            .setType("application/octet-stream")
            .putExtra(Intent.EXTRA_TITLE, name);
        bridge.executeOnMainThread(() -> {
            try {
                startActivityForResult(call, intent, "destination");
            } catch (RuntimeException unavailable) {
                clear(call);
                call.reject("No se pudo abrir el selector de archivos.");
            }
        });
    }

    // Evita incluir datos privados o archivos grandes en el estado de Android.
    @Override protected Bundle saveInstanceState() { return null; }

    private void clear(PluginCall call) {
        call.getData().remove("data");
        active.set(false);
    }

    @ActivityCallback
    private void destination(PluginCall call, ActivityResult result) {
        if (call == null) {
            active.set(false);
            return;
        }
        Intent intent = result.getData();
        Uri uri = intent == null ? null : intent.getData();
        if (result.getResultCode() != Activity.RESULT_OK || uri == null || !"content".equals(uri.getScheme())) {
            clear(call);
            call.reject("Archivo sin guardar.");
            return;
        }
        bridge.execute(() -> write(call, uri));
    }

    private void write(PluginCall call, Uri uri) {
        try {
            byte[] data = Base64.decode(call.getString("data"), Base64.NO_WRAP);
            if (data.length == 0 || data.length > LIMIT) throw new IOException();
            try (OutputStream stream = getContext().getContentResolver().openOutputStream(uri, "wt")) {
                if (stream == null) throw new IOException();
                stream.write(data);
            }
            call.resolve();
        } catch (IOException | RuntimeException failure) {
            call.reject("No se pudo guardar. Revisa el espacio y prueba otro destino.");
        } finally {
            clear(call);
        }
    }

    // Adaptado de PrintPlugin de openGym. Se imprime la página actual con sus estilos de impresión.
    @PluginMethod
    public void print(PluginCall call) {
        bridge.executeOnMainThread(() -> {
            try {
                PrintManager printManager = (PrintManager) getActivity().getSystemService(Context.PRINT_SERVICE);
                if (printManager == null) throw new IllegalStateException();
                String title = "OpenCoach";
                printManager.print(title, bridge.getWebView().createPrintDocumentAdapter(title),
                    new PrintAttributes.Builder().setMediaSize(PrintAttributes.MediaSize.ISO_A4).build());
                call.resolve();
            } catch (RuntimeException failure) {
                call.reject("La impresión no está disponible.");
            }
        });
    }
}
