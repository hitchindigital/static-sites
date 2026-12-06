<?php
/**
 * ICUK relay for the Hitchin Group broadband checker (check.hitchin.digital).
 *
 * ICUK only accepts API calls from allow-listed IPs; this server's IP is on that list.
 * The relay holds no credentials: the checker sends them with each call and they are
 * passed straight on. Only three ICUK endpoints can be reached:
 *   POST ?p=token                      -> /oauth/token
 *   GET  ?p=address&pc=SG51JE          -> /broadband/address/{postcode}
 *   GET  ?p=availability&pc=SG51JE     -> /broadband/availability/{postcode}
 *   POST ?p=availability  (JSON body)  -> /broadband/availability
 */

header('Content-Type: application/json');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');

const ICUK = 'https://api.interdns.co.uk';

function out($code, $body) {
    http_response_code($code);
    echo is_string($body) ? $body : json_encode($body);
    exit;
}

$p = $_GET['p'] ?? '';
$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
$auth = $_SERVER['HTTP_X_ICUK_AUTH'] ?? '';   // "Basic …" for token, "Bearer …" otherwise
if (strlen($auth) > 4096 || preg_match('/[\r\n]/', $auth)) out(400, ['error' => 'bad request']);
$pc = strtoupper(preg_replace('/[^A-Za-z0-9]/', '', $_GET['pc'] ?? ''));
$validPc = (bool) preg_match('/^[A-Z]{1,2}[0-9][A-Z0-9]?[0-9][A-Z]{2}$/', $pc);

if ($p === 'token' && $method === 'POST' && strncmp($auth, 'Basic ', 6) === 0) {
    $url = ICUK . '/oauth/token';
    $body = 'grant_type=client_credentials';
    $type = 'application/x-www-form-urlencoded';
} elseif ($p === 'address' && $method === 'GET' && $validPc && strncmp($auth, 'Bearer ', 7) === 0) {
    $url = ICUK . '/broadband/address/' . $pc;
    $body = null;
} elseif ($p === 'availability' && $method === 'GET' && $validPc && strncmp($auth, 'Bearer ', 7) === 0) {
    $url = ICUK . '/broadband/availability/' . $pc;
    $body = null;
} elseif ($p === 'availability' && $method === 'POST' && strncmp($auth, 'Bearer ', 7) === 0) {
    $raw = file_get_contents('php://input', false, null, 0, 8192);
    $addr = json_decode($raw, true);
    if (!is_array($addr)) out(400, ['error' => 'bad request']);
    $url = ICUK . '/broadband/availability';
    $body = json_encode($addr);
    $type = 'application/json';
} else {
    out(404, ['error' => 'not found']);
}

$headers = ['ApiPlatform: LIVE', 'Accept: application/json', 'Authorization: ' . $auth];
if ($body !== null) $headers[] = 'Content-Type: ' . $type;

$ch = curl_init($url);
curl_setopt_array($ch, [
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_HTTPHEADER => $headers,
    CURLOPT_CONNECTTIMEOUT => 5,
    CURLOPT_TIMEOUT => 20,
    CURLOPT_FOLLOWLOCATION => false,
    CURLOPT_HEADERFUNCTION => function ($c, $h) { global $rh; $rh[] = trim($h); return strlen($h); },
]);
$rh = [];
if ($body !== null) {
    curl_setopt($ch, CURLOPT_POST, true);
    curl_setopt($ch, CURLOPT_POSTFIELDS, $body);
}
$resp = curl_exec($ch);
$code = curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

if ($resp === false) out(502, ['error' => 'upstream unreachable']);
if (($_SERVER['HTTP_X_RELAY_DEBUG'] ?? '') === 'icuk-7f3a' && $code >= 400) { // TEMP
    out($code, ['debug_headers' => array_values(array_filter($rh)), 'sent' => $body, 'body' => $resp]);
}
out($code ?: 502, $resp);
