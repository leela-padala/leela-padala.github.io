#include <oqs/oqs.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

static bool demonstrate_key_establishment(void) {
    uint8_t public_key[OQS_KEM_ml_kem_768_length_public_key];
    uint8_t secret_key[OQS_KEM_ml_kem_768_length_secret_key];
    uint8_t ciphertext[OQS_KEM_ml_kem_768_length_ciphertext];
    uint8_t sender_secret[OQS_KEM_ml_kem_768_length_shared_secret];
    uint8_t receiver_secret[OQS_KEM_ml_kem_768_length_shared_secret];

    bool matches = OQS_KEM_ml_kem_768_keypair(public_key, secret_key) == OQS_SUCCESS
        && OQS_KEM_ml_kem_768_encaps(ciphertext, sender_secret, public_key) == OQS_SUCCESS
        && OQS_KEM_ml_kem_768_decaps(receiver_secret, ciphertext, secret_key) == OQS_SUCCESS
        && OQS_MEM_secure_bcmp(sender_secret, receiver_secret, sizeof(sender_secret)) == 0;
    OQS_MEM_cleanse(secret_key, sizeof(secret_key));
    OQS_MEM_cleanse(sender_secret, sizeof(sender_secret));
    OQS_MEM_cleanse(receiver_secret, sizeof(receiver_secret));
    printf("%s ML-KEM-768: sender and recipient derive the same shared secret\n", matches ? "PASS" : "FAIL");
    return matches;
}

static bool demonstrate_signatures(void) {
    static const uint8_t message[] = "Synthetic payments artifact v1";
    static const uint8_t changed[] = "Synthetic payments artifact v2";
    uint8_t public_key[OQS_SIG_ml_dsa_65_length_public_key];
    uint8_t secret_key[OQS_SIG_ml_dsa_65_length_secret_key];
    uint8_t signature[OQS_SIG_ml_dsa_65_length_signature];
    size_t signature_length = 0;

    bool verified = OQS_SIG_ml_dsa_65_keypair(public_key, secret_key) == OQS_SUCCESS
        && OQS_SIG_ml_dsa_65_sign(signature, &signature_length, message, sizeof(message) - 1, secret_key) == OQS_SUCCESS
        && OQS_SIG_ml_dsa_65_verify(message, sizeof(message) - 1, signature, signature_length, public_key) == OQS_SUCCESS;
    bool altered_rejected = verified
        && OQS_SIG_ml_dsa_65_verify(changed, sizeof(changed) - 1, signature, signature_length, public_key) != OQS_SUCCESS;
    OQS_MEM_cleanse(secret_key, sizeof(secret_key));
    printf("%s ML-DSA-65: signature verifies for the original artifact\n", verified ? "PASS" : "FAIL");
    printf("%s ML-DSA-65: the same signature fails for the changed artifact\n", altered_rejected ? "PASS" : "FAIL");
    return verified && altered_rejected;
}

int main(void) {
    OQS_init();
    printf("Open Quantum Safe liboqs %s\n", OQS_version());
    bool key_establishment_ok = demonstrate_key_establishment();
    bool signatures_ok = demonstrate_signatures();
    OQS_destroy();
    return key_establishment_ok && signatures_ok ? 0 : 1;
}
