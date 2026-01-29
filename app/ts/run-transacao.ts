/**
 * Runner para ser chamado via subprocess pelo Django.
 * Lê JSON do stdin: chave_privada_base58, carteira_destino, valor_minimo, valor_sol (opcional).
 * Escreve em stdout JSON: { ok: true, signature } ou { ok: false, erro: string }.
 */
import { createInterface } from "readline";
import { criaEEnviaTransacaoSendMainnet } from "./cria-transacao-send-post-mainnet.ts";

async function main(): Promise<void> {
  const rl = createInterface({ input: process.stdin, encoding: "utf-8" });
  const lines: string[] = [];
  for await (const line of rl) lines.push(line);
  const raw = lines.join("\n").trim();
  let input: Record<string, unknown>;
  try {
    input = JSON.parse(raw || "{}") as Record<string, unknown>;
  } catch {
    process.stdout.write(JSON.stringify({ ok: false, erro: "JSON inválido no stdin" }) + "\n");
    process.exit(1);
  }
  const chavePrivadaBase58 = String(input.chave_privada_base58 ?? "").trim();
  const carteiraDestino = String(input.carteira_destino ?? "").trim();
  const valorMinimo = input.valor_minimo === true || input.valor_minimo === "true" || input.valor_minimo === "1";
  const valorSOL = input.valor_sol != null ? Number(input.valor_sol) : undefined;
  try {
    const signature = await criaEEnviaTransacaoSendMainnet(
      chavePrivadaBase58,
      carteiraDestino,
      valorMinimo,
      valorSOL
    );
    process.stdout.write(JSON.stringify({ ok: true, signature }) + "\n");
  } catch (err: unknown) {
    const msg = err instanceof Error ? err.message : String(err);
    process.stdout.write(JSON.stringify({ ok: false, erro: msg }) + "\n");
    process.exit(1);
  }
}

main().then(
  () => process.exit(0),
  (err) => {
    process.stdout.write(JSON.stringify({ ok: false, erro: err instanceof Error ? err.message : String(err) }) + "\n");
    process.exit(1);
  }
);
