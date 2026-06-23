package modifiedcode // it should be in the same package as the original code, e.g., "main" or "checkoutservice"
// // ============================================================
// // B.1 Modifikasi mustConnGRPC() — Dukungan TLS untuk Cloud Run
// // File: src/frontend/main.go (dan src/checkoutservice/main.go)
// // ============================================================
// //
// // Modifikasi fungsi mustConnGRPC() agar mendukung koneksi TLS
// // saat berkomunikasi melalui port 443 (Cloud Run).
// // Bersifat backward-compatible: satu codebase untuk kedua deployment.

// import (
// 	"context"
// 	"crypto/tls"
// 	"log"
// 	"strings"

// 	"google.golang.org/grpc"
// 	"google.golang.org/grpc/credentials"
// 	"google.golang.org/grpc/credentials/insecure"
// )

// func mustConnGRPC(ctx context.Context, addr string) *grpc.ClientConn {
// 	var opts []grpc.DialOption

// 	// Deteksi port: jika port 443 (Cloud Run), gunakan TLS
// 	// Jika port lain (Kubernetes internal), gunakan plaintext
// 	if strings.HasSuffix(addr, ":443") {
// 		// Cloud Run: gunakan TLS
// 		creds := credentials.NewTLS(&tls.Config{})
// 		opts = append(opts, grpc.WithTransportCredentials(creds))
// 	} else {
// 		// Kubernetes: gunakan plaintext
// 		opts = append(opts, grpc.WithTransportCredentials(insecure.NewCredentials()))
// 	}

// 	conn, err := grpc.DialContext(ctx, addr, opts...)
// 	if err != nil {
// 		log.Fatalf("failed to connect to %s: %v", addr, err)
// 	}
// 	return conn
// }