package io.github.myfitnessapp33.app;

import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Point;
import android.util.Base64;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.text.Text;
import com.google.mlkit.vision.text.TextRecognition;
import com.google.mlkit.vision.text.TextRecognizer;
import com.google.mlkit.vision.text.latin.TextRecognizerOptions;

/**
 * Scan label: Google's text reader (ML Kit, packed in the app, runs on the phone, also offline). It gives pieces of text with their
 * place in the photo; label-ocr.js puts them together to rows and finds the numbers.
 */
@CapacitorPlugin(name = "Label")
public class LabelPlugin extends Plugin {

    private TextRecognizer reader;

    /** jpeg: the photo as base64 -> lines: [{ t: text, p: [x, y of the four corners, from the top left of the text, clockwise] }] */
    @PluginMethod
    public void read(PluginCall call) {
        try {
            byte[] b = Base64.decode(call.getString("jpeg", ""), Base64.DEFAULT);
            Bitmap photo = BitmapFactory.decodeByteArray(b, 0, b.length);
            if (photo == null) {
                call.reject("no photo");
                return;
            }
            if (reader == null) reader = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS);
            reader
                .process(InputImage.fromBitmap(photo, 0))
                .addOnSuccessListener((text) -> call.resolve(new JSObject().put("lines", lines(text))))
                .addOnFailureListener((e) -> call.reject(String.valueOf(e.getMessage())));
        } catch (RuntimeException e) {
            call.reject(String.valueOf(e.getMessage()));
        }
    }

    private static JSArray lines(Text text) {
        JSArray out = new JSArray();
        for (Text.TextBlock block : text.getTextBlocks()) {
            for (Text.Line line : block.getLines()) {
                Point[] c = line.getCornerPoints();
                if (c == null || c.length != 4) continue;
                JSArray p = new JSArray();
                for (Point q : c) {
                    p.put(q.x);
                    p.put(q.y);
                }
                out.put(new JSObject().put("t", line.getText()).put("p", p));
            }
        }
        return out;
    }

    @Override
    protected void handleOnDestroy() {
        if (reader != null) reader.close();
        reader = null;
    }
}
