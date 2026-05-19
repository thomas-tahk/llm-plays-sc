package sc;

import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.IOException;

/**
 * Length-prefixed JSON frame codec.
 *
 * Frame layout: 4-byte big-endian unsigned length, then UTF-8 JSON payload.
 * See docs/protocol/v0.md.
 */
public final class Wire {
    public static final int MAX_FRAME_BYTES = 1 << 20; // 1 MiB sanity cap

    private Wire() {}

    public static byte[] readFrame(DataInputStream in) throws IOException {
        int length = in.readInt(); // DataInputStream.readInt is big-endian
        if (length <= 0 || length > MAX_FRAME_BYTES) {
            throw new IOException("invalid frame length: " + length);
        }
        byte[] payload = new byte[length];
        in.readFully(payload);
        return payload;
    }

    public static void writeFrame(DataOutputStream out, byte[] payload) throws IOException {
        if (payload.length == 0 || payload.length > MAX_FRAME_BYTES) {
            throw new IOException("invalid frame size: " + payload.length);
        }
        out.writeInt(payload.length);
        out.write(payload);
        out.flush();
    }
}
