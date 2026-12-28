import com.android.apksig.ApkSigner;
import com.android.apksig.ApkVerifier;
import java.io.File;
import java.io.FileInputStream;
import java.security.KeyStore;
import java.security.PrivateKey;
import java.security.cert.Certificate;
import java.security.cert.X509Certificate;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class ApkSignerTool {
    public static void main(String[] args) {
        if (args.length < 2) {
            System.err.println("Usage: java ApkSignerTool <in-apk> <out-apk> [keystore] [alias] [storepass]");
            System.exit(1);
        }
        File inApk = new File(args[0]);
        File outApk = new File(args[1]);
        String ksPath = args.length > 2 ? args[2] : "C:\\Users\\ADMIN\\.android\\debug.keystore";
        String alias = args.length > 3 ? args[3] : "androiddebugkey";
        char[] pass = (args.length > 4 ? args[4] : "android").toCharArray();

        try {
            System.out.println("Loading keystore: " + ksPath);
            KeyStore ks = KeyStore.getInstance("PKCS12");
            try (FileInputStream fis = new FileInputStream(ksPath)) {
                ks.load(fis, pass);
            }
            PrivateKey key = (PrivateKey) ks.getKey(alias, pass);
            Certificate[] chain = ks.getCertificateChain(alias);
            List<X509Certificate> certs = new ArrayList<>();
            for (Certificate c : chain) {
                certs.add((X509Certificate) c);
            }

            ApkSigner.SignerConfig config = new ApkSigner.SignerConfig.Builder(alias, key, certs).build();
            System.out.println("Signing APK: " + inApk.getAbsolutePath() + " -> " + outApk.getAbsolutePath());

            ApkSigner signer = new ApkSigner.Builder(Collections.singletonList(config))
                .setInputApk(inApk)
                .setOutputApk(outApk)
                .setV1SigningEnabled(true)
                .setV2SigningEnabled(true)
                .setV3SigningEnabled(true)
                .build();

            signer.sign();
            System.out.println("Signing completed successfully.");

            System.out.println("Verifying signed APK...");
            ApkVerifier verifier = new ApkVerifier.Builder(outApk).build();
            ApkVerifier.Result result = verifier.verify();
            System.out.println("Verification verified: " + result.isVerified());
            System.out.println("V1 verified: " + result.isVerifiedUsingV1Scheme());
            System.out.println("V2 verified: " + result.isVerifiedUsingV2Scheme());
            System.out.println("V3 verified: " + result.isVerifiedUsingV3Scheme());

            if (!result.isVerified()) {
                System.err.println("Verification errors: " + result.getErrors());
                System.exit(2);
            }
        } catch (Exception e) {
            e.printStackTrace();
            System.exit(3);
        }
    }
}
