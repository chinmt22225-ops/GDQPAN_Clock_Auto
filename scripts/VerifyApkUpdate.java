import com.android.apksig.ApkVerifier;
import java.io.*;
import java.security.*;
import java.security.cert.*;
import java.util.*;
public class VerifyApkUpdate {
  static String hash(java.security.cert.Certificate cert) throws Exception {
    return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(cert.getEncoded()));
  }
  public static void main(String[] args) throws Exception {
    ApkVerifier.Result original = new ApkVerifier.Builder(new File(args[0])).build().verify();
    if (!original.isVerified()) throw new Exception("Original signature invalid: " + original.getErrors());
    String expected = hash(original.getSignerCertificates().get(0));
    System.out.println("Original verified; certificate SHA-256: " + expected);
    if (args.length == 2) {
      KeyStore store = KeyStore.getInstance("PKCS12");
      try (InputStream in = new FileInputStream(args[1])) {store.load(in, "android".toCharArray());}
      if (!expected.equals(hash(store.getCertificate("androiddebugkey")))) throw new Exception("Signing key differs from original APK");
      System.out.println("Signing key matches original APK");
    } else {
      ApkVerifier.Result updated = new ApkVerifier.Builder(new File(args[2])).build().verify();
      if (!updated.isVerified() || !expected.equals(hash(updated.getSignerCertificates().get(0)))) throw new Exception("Updated APK signature/certificate mismatch");
      System.out.println("Update verified; matching certificate; V1="+updated.isVerifiedUsingV1Scheme()+" V2="+updated.isVerifiedUsingV2Scheme()+" V3="+updated.isVerifiedUsingV3Scheme());
    }
  }
}
