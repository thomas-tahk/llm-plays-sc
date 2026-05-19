package sc;

import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
import java.nio.charset.StandardCharsets;

/**
 * Iteration-zero stub bot.
 *
 * Acts as the TCP server (bot listens, strategist connects, per docs/protocol/v0.md).
 * Performs one round-trip: receive strategist Handshake, send bot Handshake,
 * send one canned Observation, receive one DecisionBundle, print it, exit 0.
 *
 * Schema validation on the bot side is deferred to a later iteration once
 * JBWAPI is wired in — at that point we'll bring in a JSON library and POJOs.
 * For now we only do enough to confirm the wire contract round-trips.
 */
public final class StubBot {
    private static final int PROTOCOL_VERSION = 0;
    private static final String BOT_NAME = "stub-bot-v0.1";

    public static void main(String[] args) throws Exception {
        int port = 11111;
        for (int i = 0; i < args.length; i++) {
            if ("--port".equals(args[i]) && i + 1 < args.length) {
                port = Integer.parseInt(args[++i]);
            }
        }

        try (ServerSocket server = new ServerSocket(
                port, 1, InetAddress.getByName("127.0.0.1"))) {
            System.err.println("bot: listening on 127.0.0.1:" + port);

            try (Socket socket = server.accept();
                 DataInputStream in = new DataInputStream(
                         new BufferedInputStream(socket.getInputStream()));
                 DataOutputStream out = new DataOutputStream(
                         new BufferedOutputStream(socket.getOutputStream()))) {
                System.err.println("bot: strategist connected from "
                        + socket.getRemoteSocketAddress());

                byte[] hs = Wire.readFrame(in);
                String hsJson = new String(hs, StandardCharsets.UTF_8);
                System.out.println("RECV_HANDSHAKE " + hsJson);
                if (!hsJson.contains("\"protocol_version\":" + PROTOCOL_VERSION)) {
                    System.err.println("bot: protocol mismatch in handshake; closing");
                    System.exit(2);
                }

                String botHs = "{\"type\":\"Handshake\","
                        + "\"protocol_version\":" + PROTOCOL_VERSION + ","
                        + "\"bot\":\"" + BOT_NAME + "\"}";
                Wire.writeFrame(out, botHs.getBytes(StandardCharsets.UTF_8));

                Wire.writeFrame(out, CANNED_OBSERVATION.getBytes(StandardCharsets.UTF_8));

                byte[] bundleBytes = Wire.readFrame(in);
                String bundleJson = new String(bundleBytes, StandardCharsets.UTF_8);
                System.out.println("RECV_BUNDLE " + bundleJson);
            }
        }
    }

    private static final String CANNED_OBSERVATION =
            "{"
                    + "\"type\":\"Observation\","
                    + "\"protocol_version\":0,"
                    + "\"game_time\":188,"
                    + "\"wall_time\":12.4,"
                    + "\"digest\":{"
                    +   "\"identity\":{\"our_race\":\"T\",\"enemy_race\":\"Z\",\"map\":\"Fighting Spirit\"},"
                    +   "\"economy\":{\"supply\":\"14/19\",\"workers\":14,\"minerals\":250,\"gas\":0},"
                    +   "\"production\":[{\"what\":\"Barracks\",\"eta_s\":22,\"progress\":0.7}],"
                    +   "\"defense\":{\"bunkers\":0,\"walled\":false,\"choke_covered\":false},"
                    +   "\"army_own\":{\"Marine\":0,\"SCV\":14},"
                    +   "\"army_seen\":[{\"type\":\"Zergling\",\"count\":6,\"region\":\"natural_choke\",\"last_seen\":188}],"
                    +   "\"position\":{\"posture\":\"greedy_econ\",\"build\":\"14CC FE\",\"target_comp\":\"marine+medic\"},"
                    +   "\"events_recent\":[\"T+2:14 scouted enemy: no pool visible\"]"
                    + "},"
                    + "\"events\":[{\"type\":\"EnemyCombatSpotted\",\"unit\":\"Zergling\",\"count\":6,\"eta_s\":22}]"
                    + "}";
}
