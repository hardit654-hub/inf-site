<?php
// Файл собирается из частей src/api/ (build.py). Править части там, а не этот файл.
/*
 * API личных кабинетов: вход, прогресс по курсам, кабинет учителя.
 * Настройки базы берутся из config.php рядом (его пишет автозагрузка из секретов GitHub,
 * в репозитории его нет). Таблицы создаются сами при первом запросе.
 * Совместимо с PHP 7.2+ и MySQL 5.7+/8 (локально для проверки — SQLite).
 */
declare(strict_types=1);
error_reporting(E_ALL);
ini_set('display_errors', '0');
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: same-origin');

const SESSION_DAYS = 180;
const COOKIE = 'inf_sid';
const MAX_DATA = 400000;

function out($data, int $code = 200) { http_response_code($code); echo json_encode($data, JSON_UNESCAPED_UNICODE); exit; }
function fail(string $msg, int $code = 400) { out(['ok' => false, 'error' => $msg], $code); }

set_exception_handler(function ($e) {
    error_log('inf api: ' . $e->getMessage());
    fail('Ошибка сервера. Попробуйте ещё раз чуть позже.', 500);
});

$cfgFile = __DIR__ . '/config.php';
if (!is_file($cfgFile)) fail('Сервер не настроен (нет config.php)', 500);
$CFG = require $cfgFile;

$pdo = new PDO($CFG['dsn'], $CFG['user'] ?? null, $CFG['pass'] ?? null, [
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
    PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
    PDO::ATTR_EMULATE_PREPARES => false,
]);
$MYSQL = $pdo->getAttribute(PDO::ATTR_DRIVER_NAME) === 'mysql';

function schema(PDO $pdo, bool $mysql) {
    $ai = $mysql ? 'INT AUTO_INCREMENT PRIMARY KEY' : 'INTEGER PRIMARY KEY AUTOINCREMENT';
    $tail = $mysql ? ' ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci' : '';
    $text = $mysql ? 'MEDIUMTEXT' : 'TEXT';
    $pdo->exec("CREATE TABLE IF NOT EXISTS inf_users (
        id $ai, login VARCHAR(64) NOT NULL UNIQUE, name VARCHAR(128) NOT NULL, role VARCHAR(16) NOT NULL,
        pass_hash VARCHAR(255) NOT NULL, note VARCHAR(255) NOT NULL DEFAULT '',
        created_at INT NOT NULL, last_seen INT NOT NULL DEFAULT 0)$tail");
    $pdo->exec("CREATE TABLE IF NOT EXISTS inf_sessions (
        token CHAR(64) NOT NULL PRIMARY KEY, user_id INT NOT NULL, created_at INT NOT NULL, expires INT NOT NULL)$tail");
    $pdo->exec("CREATE TABLE IF NOT EXISTS inf_progress (
        user_id INT NOT NULL, ckey VARCHAR(64) NOT NULL, data $text NOT NULL, updated INT NOT NULL,
        resets INT NOT NULL DEFAULT 0, PRIMARY KEY (user_id, ckey))$tail");
    $pdo->exec("CREATE TABLE IF NOT EXISTS inf_coins (
        user_id INT NOT NULL, ckey VARCHAR(64) NOT NULL, sid VARCHAR(32) NOT NULL, amount INT NOT NULL, created INT NOT NULL,
        PRIMARY KEY (user_id, ckey, sid))$tail");
    $pdo->exec("CREATE TABLE IF NOT EXISTS inf_student_info (
        user_id INT NOT NULL PRIMARY KEY, schedule TEXT, homework TEXT, hw_due VARCHAR(10) NOT NULL DEFAULT '',
        hw_set INT NOT NULL DEFAULT 0, hw_done INT NOT NULL DEFAULT 0, updated INT NOT NULL DEFAULT 0)$tail");
    try { $pdo->query('SELECT hw_tasks FROM inf_student_info LIMIT 0'); }
    catch (Exception $e) { $pdo->exec('ALTER TABLE inf_student_info ADD COLUMN hw_tasks TEXT'); }
    // отметки учителя по заданиям ЕГЭ 1–27: {"4":"g","12":"y","22":"r"}
    // задачи домашки, срок которых уже прошёл, а они не были решены (плашка «ПРОСРОЧЕНО»)
    try { $pdo->query('SELECT hw_late FROM inf_student_info LIMIT 0'); }
    catch (Exception $e) { $pdo->exec('ALTER TABLE inf_student_info ADD COLUMN hw_late TEXT'); }
    try { $pdo->query('SELECT skills FROM inf_student_info LIMIT 0'); }
    catch (Exception $e) { $pdo->exec('ALTER TABLE inf_student_info ADD COLUMN skills TEXT'); }
    // категория ученика: «Школа» / «Репетиторство» (новая колонка, по умолчанию пустая)
    try { $pdo->query('SELECT cat FROM inf_users LIMIT 0'); }
    catch (Exception $e) { $pdo->exec("ALTER TABLE inf_users ADD COLUMN cat VARCHAR(32) NOT NULL DEFAULT ''"); }
    // класс ученика (5, 9, 10, 11; 0 — не задан) и назначенные курсы (через запятую; пусто — открыты все)
    try { $pdo->query('SELECT grade FROM inf_users LIMIT 0'); }
    catch (Exception $e) { $pdo->exec('ALTER TABLE inf_users ADD COLUMN grade INT NOT NULL DEFAULT 0'); }
    try { $pdo->query('SELECT courses FROM inf_users LIMIT 0'); }
    catch (Exception $e) { $pdo->exec("ALTER TABLE inf_users ADD COLUMN courses VARCHAR(255) NOT NULL DEFAULT ''"); }
    // пароль ученика в зашифрованном виде (его видит только учитель; хэш для входа хранится отдельно)
    try { $pdo->query('SELECT pass_enc FROM inf_users LIMIT 0'); }
    catch (Exception $e) { $pdo->exec('ALTER TABLE inf_users ADD COLUMN pass_enc TEXT'); }
    // бан в чате: 1 — ученик не может писать в чат сайта
    try { $pdo->query('SELECT chat_ban FROM inf_users LIMIT 0'); }
    catch (Exception $e) { $pdo->exec('ALTER TABLE inf_users ADD COLUMN chat_ban INT NOT NULL DEFAULT 0'); }
    // закрытые материалы (варианты СтатГрада и т. п.): видны только вошедшим
    $blob = $mysql ? 'MEDIUMBLOB' : 'BLOB';
    $pdo->exec("CREATE TABLE IF NOT EXISTS inf_materials (
        mid VARCHAR(40) NOT NULL PRIMARY KEY, title VARCHAR(200) NOT NULL, course $text NOT NULL, catalog $text NOT NULL,
        created INT NOT NULL, updated INT NOT NULL)$tail");
    $pdo->exec("CREATE TABLE IF NOT EXISTS inf_mfiles (
        mid VARCHAR(40) NOT NULL, name VARCHAR(190) NOT NULL, part INT NOT NULL, data $blob NOT NULL,
        PRIMARY KEY (mid, name, part))$tail");
    // «огоньки»: ученик отмечает задачу как сложную, видят все
    $pdo->exec("CREATE TABLE IF NOT EXISTS inf_fires (
        user_id INT NOT NULL, ckey VARCHAR(64) NOT NULL, sid VARCHAR(32) NOT NULL, created INT NOT NULL,
        PRIMARY KEY (user_id, ckey, sid))$tail");
    $pdo->exec("CREATE TABLE IF NOT EXISTS inf_attempts (
        id $ai, k VARCHAR(128) NOT NULL, ts INT NOT NULL)$tail");
    // заявки на поездки (форма gsvv.ru/forms): предварительная запись родителей
    $pdo->exec("CREATE TABLE IF NOT EXISTS inf_trips (
        id $ai, kid VARCHAR(200) NOT NULL, parent VARCHAR(140) NOT NULL, phone VARCHAR(24) NOT NULL,
        grade INT NOT NULL DEFAULT 0, profile VARCHAR(16) NOT NULL DEFAULT '', note VARCHAR(700) NOT NULL DEFAULT '',
        agree INT NOT NULL DEFAULT 0, created INT NOT NULL, ip VARCHAR(64) NOT NULL DEFAULT '')$tail");
    // чат сайта: сообщения живут сутки (старые удаляются при отправке нового)
    $pdo->exec("CREATE TABLE IF NOT EXISTS inf_chat (
        id $ai, user_id INT NOT NULL, text VARCHAR(800) NOT NULL, created INT NOT NULL)$tail");
}
schema($pdo, $MYSQL);

function q(string $sql, array $args = []) { global $pdo; $s = $pdo->prepare($sql); $s->execute($args); return $s; }
function one(string $sql, array $args = []) { $r = q($sql, $args)->fetch(); return $r === false ? null : $r; }

/* ---------- запрос ---------- */
$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
$action = (string)($_GET['action'] ?? '');
$IN = [];
if ($method === 'POST') {
    // Защита от подделки запросов с чужих сайтов: обычная форма не может поставить этот заголовок.
    if (($_SERVER['HTTP_X_INF'] ?? '') !== '1') fail('Неверный запрос', 403);
    $raw = file_get_contents('php://input');
    $big = in_array($action, ['material_put', 'mfile_put'], true);  // загрузка материалов учителем
    if (strlen((string)$raw) > ($big ? 3000000 : MAX_DATA + 10000)) fail('Слишком большой запрос', 413);
    $IN = $action === 'mfile_put' ? [] : json_decode((string)$raw, true);
    if (!is_array($IN)) $IN = [];
}
function arg(string $k, $def = '') { global $IN; return array_key_exists($k, $IN) ? $IN[$k] : $def; }
function need_post() { global $method; if ($method !== 'POST') fail('Нужен POST', 405); }

/* ---------- сессии ---------- */
function cookie_path(): string {
    $p = dirname(dirname($_SERVER['SCRIPT_NAME'] ?? '/api/index.php'));
    $p = str_replace('\\', '/', $p);
    return rtrim($p, '/') . '/';
}
function https(): bool {
    return (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off')
        || (($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https')
        || (($_SERVER['SERVER_PORT'] ?? '') === '443');
}
function set_cookie(string $val, int $expires) {
    $c = COOKIE . '=' . $val . '; Path=' . cookie_path() . '; HttpOnly; SameSite=Lax';
    $c .= $expires > 0 ? '; Expires=' . gmdate('D, d M Y H:i:s', $expires) . ' GMT; Max-Age=' . max(0, $expires - time()) : '; Max-Age=0';
    if (https()) $c .= '; Secure';
    header('Set-Cookie: ' . $c, false);
}
function token_hash(string $t): string { return hash('sha256', $t); }
function start_session(int $uid) {
    $t = bin2hex(random_bytes(32));
    $exp = time() + SESSION_DAYS * 86400;
    q('INSERT INTO inf_sessions (token, user_id, created_at, expires) VALUES (?,?,?,?)', [token_hash($t), $uid, time(), $exp]);
    set_cookie($t, $exp);
}
function current_user() {
    static $u = false;
    if ($u !== false) return $u;
    $u = null;
    $t = $_COOKIE[COOKIE] ?? '';
    if (!preg_match('/^[0-9a-f]{64}$/', $t)) return null;
    $r = one('SELECT u.id, u.login, u.name, u.role, u.grade, u.courses, u.last_seen FROM inf_sessions s JOIN inf_users u ON u.id = s.user_id
              WHERE s.token = ? AND s.expires > ?', [token_hash($t), time()]);
    if ($r) {
        $r['id'] = (int)$r['id'];
        if ((int)$r['last_seen'] < time() - 60) q('UPDATE inf_users SET last_seen = ? WHERE id = ?', [time(), $r['id']]);
        unset($r['last_seen']);
        $u = $r;
    }
    return $u;
}
function need_user() { $u = current_user(); if (!$u) fail('Нужно войти', 401); return $u; }
function need_teacher() { $u = need_user(); if ($u['role'] !== 'teacher') fail('Только для учителя', 403); return $u; }
function public_user($u) { return $u ? ['id' => (int)$u['id'], 'login' => $u['login'], 'name' => $u['name'], 'role' => $u['role'],
    'grade' => (int)($u['grade'] ?? 0), 'courses' => courses_list($u['courses'] ?? '')] : null; }

/* ---------- защита от подбора пароля ---------- */
function client_ip(): string { return substr((string)($_SERVER['REMOTE_ADDR'] ?? ''), 0, 64); }
function throttle(string $login) {
    $since = time() - 900;
    q('DELETE FROM inf_attempts WHERE ts < ?', [time() - 86400]);
    $ip = one('SELECT COUNT(*) AS n FROM inf_attempts WHERE k = ? AND ts > ?', ['ip:' . client_ip(), $since]);
    $lg = one('SELECT COUNT(*) AS n FROM inf_attempts WHERE k = ? AND ts > ?', ['login:' . $login, $since]);
    if ((int)$ip['n'] >= 30 || (int)$lg['n'] >= 10) fail('Слишком много неудачных попыток. Подождите 15 минут.', 429);
}
function attempt_failed(string $login) {
    q('INSERT INTO inf_attempts (k, ts) VALUES (?, ?)', ['ip:' . client_ip(), time()]);
    q('INSERT INTO inf_attempts (k, ts) VALUES (?, ?)', ['login:' . $login, time()]);
}

/* ---------- логины и пароли ---------- */
function norm_login(string $s): string { return strtolower(trim($s)); }
function valid_login(string $s): bool { return (bool)preg_match('/^[a-z0-9][a-z0-9._-]{1,31}$/', $s); }
function translit(string $s): string {
    $map = ['а'=>'a','б'=>'b','в'=>'v','г'=>'g','д'=>'d','е'=>'e','ё'=>'e','ж'=>'zh','з'=>'z','и'=>'i','й'=>'y','к'=>'k','л'=>'l','м'=>'m',
        'н'=>'n','о'=>'o','п'=>'p','р'=>'r','с'=>'s','т'=>'t','у'=>'u','ф'=>'f','х'=>'h','ц'=>'ts','ч'=>'ch','ш'=>'sh','щ'=>'sch','ъ'=>'',
        'ы'=>'y','ь'=>'','э'=>'e','ю'=>'yu','я'=>'ya'];
    $s = mb_strtolower($s, 'UTF-8');
    $r = '';
    foreach (preg_split('//u', $s, -1, PREG_SPLIT_NO_EMPTY) as $ch) $r .= $map[$ch] ?? $ch;
    return $r;
}
function make_login(string $name): string {
    $parts = preg_split('/\s+/u', trim($name));
    $base = preg_replace('/[^a-z0-9]/', '', translit($parts[0] ?? ''));
    if (isset($parts[1])) $base .= '.' . preg_replace('/[^a-z0-9]/', '', translit($parts[1]));
    $base = trim(substr($base, 0, 24), '.');
    if (strlen($base) < 2) $base = 'uchenik';
    $login = $base;
    for ($i = 2; one('SELECT id FROM inf_users WHERE login = ?', [$login]); $i++) $login = $base . $i;
    return $login;
}
function make_password(): string {
    $abc = 'abcdefghjkmnpqrstuvwxyz23456789';
    $p = '';
    // 4 символа без похожих (0/o, 1/l): около 900 тысяч вариантов; подбор упирается в лимит 10 попыток за 15 минут
    for ($i = 0; $i < 4; $i++) $p .= $abc[random_int(0, strlen($abc) - 1)];
    return $p;
}
/* Пароль ученика хранится ещё и зашифрованным (AES-256-GCM), чтобы учитель мог его посмотреть.
   Ключ получается из config.php (его нет ни в репозитории, ни в базе): дамп базы сам по себе пароли не раскрывает. */
function pw_key(): string {
    global $CFG;
    return hash('sha256', 'inf-pw-v1|' . ($CFG['dsn'] ?? '') . '|' . ($CFG['user'] ?? '') . '|' . ($CFG['pass'] ?? '') . '|' . ($CFG['setup_code'] ?? ''), true);
}
function pw_seal(string $p): ?string {
    if (!function_exists('openssl_encrypt')) return null;
    $iv = random_bytes(12); $tag = '';
    $ct = openssl_encrypt($p, 'aes-256-gcm', pw_key(), OPENSSL_RAW_DATA, $iv, $tag);
    return $ct === false ? null : base64_encode($iv . $tag . $ct);
}
function pw_open($s): ?string {
    if (!$s || !function_exists('openssl_decrypt')) return null;
    $b = base64_decode((string)$s, true);
    if ($b === false || strlen($b) < 29) return null;
    $p = openssl_decrypt(substr($b, 28), 'aes-256-gcm', pw_key(), OPENSSL_RAW_DATA, substr($b, 0, 12), substr($b, 12, 16));
    return $p === false ? null : $p;
}
function clean_name($s): string {
    $s = trim(preg_replace('/\s+/u', ' ', (string)$s));
    if ($s === '' || mb_strlen($s, 'UTF-8') > 80) fail('Укажите имя (до 80 символов)');
    return $s;
}

/* ---------- прогресс ----------
 * Состояние курса: {pos, last, st: {"36.1/3": {v, ok, att, rev, last, seen}}}.
 * Сервер не теряет достигнутое: решённое остаётся решённым, попытки и «показать ответ» не обнуляются,
 * даже если данные пришли со старой вкладки или второго устройства. Обнулить может только «Начать заново».
 */
function merge_rec($a, $b) {
    if (!is_array($a)) return is_array($b) ? $b : $a;
    if (!is_array($b)) return $a;
    $src = (!empty($a['ok']) && empty($b['ok'])) ? $a : $b;
    $oth = $src === $a ? $b : $a;
    $r = [];
    if (array_key_exists('v', $src)) $r['v'] = $src['v']; elseif (array_key_exists('v', $oth)) $r['v'] = $oth['v'];
    if (array_key_exists('last', $src)) $r['last'] = $src['last']; elseif (array_key_exists('last', $oth)) $r['last'] = $oth['last'];
    $att = max((int)($a['att'] ?? 0), (int)($b['att'] ?? 0));
    if ($att) $r['att'] = $att;
    foreach (['ok', 'rev', 'seen'] as $k) if (!empty($a[$k]) || !empty($b[$k])) $r[$k] = true;
    if (isset($a['okAt']) || isset($b['okAt'])) $r['okAt'] = min((int)($a['okAt'] ?? PHP_INT_MAX), (int)($b['okAt'] ?? PHP_INT_MAX));
    return $r;
}
/* PHP превращает пустой объект {} в массив [] — а в браузере у массива теряются поля ok/v/att.
   Поэтому каждую запись задачи отдаём и храним как объект. */
function obj_state($m) {
    if (is_object($m)) $m = (array)$m;
    if (!is_array($m) || !isset($m['st'])) return $m;
    $o = new stdClass();
    foreach ((array)$m['st'] as $k => $v) $o->{$k} = is_array($v) ? (object)$v : $v;
    $m['st'] = $o;
    return $m;
}
function merge_state($old, $new) {
    if (!is_array($old) || !isset($old['st']) || !is_array($old['st'])) return $new;
    $r = $new;
    $st = is_array($new['st'] ?? null) ? $new['st'] : [];
    foreach ($old['st'] as $k => $v) $st[$k] = isset($st[$k]) ? merge_rec($v, $st[$k]) : $v;
    $r['st'] = (object)$st;
    return $r;
}
function valid_mid($m): string {
    $m = (string)$m;
    if (!preg_match('/^[a-z0-9][a-z0-9-]{0,39}$/', $m)) fail('Неверный номер варианта');
    return $m;
}
function valid_mname(string $f): bool { return (bool)preg_match('/^(img|files)\/[\w][\w.\-]{0,120}$/u', $f) && strpos($f, '..') === false; }
function valid_key($k): string {
    $k = (string)$k;
    if (!preg_match('/^[a-z0-9-]{1,64}$/', $k)) fail('Неверный ключ курса');
    return $k;
}

/* ---------- монетки ----------
 * За каждую решённую задачу — 3 монетки минус по одной за каждую неверную попытку (не меньше 0).
 * Если перед решением смотрели ответ — 0. Каждая задача оплачивается один раз навсегда:
 * «Начать заново» и повторное решение монеток не добавляют.
 */
const COINS_MAX = 3;
function coin_amount($rec) {
    if (!empty($rec['rev'])) return 0;
    return max(0, COINS_MAX - (int)($rec['att'] ?? 0));
}
function award_coins(int $uid, string $ckey, $state): int {
    global $MYSQL;
    if (!is_array($state) || !isset($state['st']) || !is_array($state['st'])) return 0;
    $have = [];
    foreach (q('SELECT sid FROM inf_coins WHERE user_id = ? AND ckey = ?', [$uid, $ckey])->fetchAll() as $r) $have[$r['sid']] = true;
    $gained = 0;
    $ins = ($MYSQL ? 'INSERT IGNORE' : 'INSERT OR IGNORE') . ' INTO inf_coins (user_id, ckey, sid, amount, created) VALUES (?,?,?,?,?)';
    foreach ($state['st'] as $sid => $rec) {
        $sid = (string)$sid;
        if (isset($have[$sid]) || !is_array($rec) || empty($rec['ok']) || strlen($sid) > 32) continue;
        $a = coin_amount($rec);
        if (q($ins, [$uid, $ckey, $sid, $a, time()])->rowCount() > 0) $gained += $a;
    }
    return $gained;
}
function coins_total(int $uid): int {
    $r = one('SELECT COALESCE(SUM(amount), 0) AS s FROM inf_coins WHERE user_id = ?', [$uid]);
    return (int)$r['s'];
}

/* ---------- расписание и домашка ---------- */
function info_of(int $uid): array {
    $r = one('SELECT schedule, homework, hw_tasks, hw_late, hw_due, hw_set, hw_done, skills, updated FROM inf_student_info WHERE user_id = ?', [$uid]);
    return [
        'skills' => (object)($r && $r['skills'] ? (json_decode($r['skills'], true) ?: []) : []),
        'hw_tasks' => $r && $r['hw_tasks'] ? json_decode($r['hw_tasks'], true) : [],
        'hw_late' => $r && $r['hw_late'] ? json_decode($r['hw_late'], true) : [],
        'schedule' => $r && $r['schedule'] ? json_decode($r['schedule'], true) : [],
        'homework' => $r ? (string)$r['homework'] : '',
        'hw_due' => $r ? (string)$r['hw_due'] : '',
        'hw_set' => $r ? (int)$r['hw_set'] : 0,
        'hw_done' => $r ? (int)$r['hw_done'] : 0,
    ];
}
function clean_tasks($a): array {
    // задачи домашки: ["course-ege-inf-s42|42.4/6", ...]
    $out = [];
    if (!is_array($a)) return $out;
    foreach ($a as $x) {
        $x = (string)$x;
        if (preg_match('/^[a-z0-9-]{1,64}\|[0-9.]{1,12}\/[a-z0-9]{1,8}$/', $x) && !in_array($x, $out, true)) $out[] = $x;
        if (count($out) >= 200) break;
    }
    return $out;
}
function hw_progress(int $uid, array $tasks): array {
    // сколько задач из домашки ученик уже решил
    $byKey = [];
    foreach ($tasks as $t) { [$k, $sid] = explode('|', $t, 2); $byKey[$k][] = $sid; }
    $solved = 0;
    foreach ($byKey as $k => $sids) {
        $r = one('SELECT data FROM inf_progress WHERE user_id = ? AND ckey = ?', [$uid, $k]);
        $st = $r ? (json_decode($r['data'], true)['st'] ?? []) : [];
        foreach ($sids as $sid) if (!empty($st[$sid]['ok'])) $solved++;
    }
    $days = [];
    foreach (array_keys($byKey) as $k) {
        foreach (q('SELECT sid, created FROM inf_coins WHERE user_id = ? AND ckey = ?', [$uid, $k])->fetchAll() as $c) {
            if (!in_array($k . '|' . $c['sid'], $tasks, true)) continue;
            $d = date('Y-m-d', (int)$c['created']);
            $days[$d] = ($days[$d] ?? 0) + 1;
        }
    }
    ksort($days);
    $list = [];
    foreach ($days as $d => $n) $list[] = ['d' => $d, 'n' => $n];
    return ['total' => count($tasks), 'solved' => $solved, 'days' => $list];
}
function hw_keep_new(int $uid, array $tasks, array $old): array {
    // новая домашка начинается с нуля: решённые задачи в неё не попадают (и из старой не переносятся).
    // Если набор задач не менялся (правят только текст или срок) — оставляем как есть.
    $a = $tasks; $b = $old; sort($a); sort($b);
    if ($a === $b) return $tasks;
    return hw_unsolved($uid, $tasks);
}
function solved_map(int $uid): array {
    // все решённые задачи ученика: ['course-ege-inf-s1' => ['2.1/3', ...]]
    $out = [];
    foreach (q('SELECT ckey, data FROM inf_progress WHERE user_id = ?', [$uid])->fetchAll() as $r) {
        $st = json_decode($r['data'], true)['st'] ?? [];
        $ok = [];
        if (is_array($st)) foreach ($st as $sid => $rec) if (is_array($rec) && !empty($rec['ok'])) $ok[] = (string)$sid;
        if ($ok) $out[$r['ckey']] = $ok;
    }
    return $out;
}
function hw_unsolved(int $uid, array $tasks): array {
    // задачи домашки, которые ученик ещё не решил (порядок сохраняется)
    $st = [];
    $out = [];
    foreach ($tasks as $t) {
        [$k, $sid] = explode('|', $t, 2);
        if (!isset($st[$k])) { $r = one('SELECT data FROM inf_progress WHERE user_id = ? AND ckey = ?', [$uid, $k]); $st[$k] = $r ? (json_decode($r['data'], true)['st'] ?? []) : []; }
        if (empty($st[$k][$sid]['ok'])) $out[] = $t;
    }
    return $out;
}
function clean_cat($c): string { return mb_substr(trim((string)$c), 0, 32, 'UTF-8'); }
// класс ученика: только 5, 9, 10, 11 (0 — не задан)
function clean_grade($g): int { $g = (int)$g; return in_array($g, [5, 9, 10, 11], true) ? $g : 0; }
// назначенные курсы: ЕГЭ, ОГЭ, 7 класс, Электронные таблицы. Пустой список — открыты все курсы
const COURSE_IDS = ['ege-inf', 'oge-inf', 'inf7', 'excel', 'py'];
function courses_list($s): array { return array_values(array_intersect(COURSE_IDS, explode(',', (string)$s))); }
function clean_courses($a): string { return implode(',', array_values(array_intersect(COURSE_IDS, is_array($a) ? array_map('strval', $a) : []))); }
function clean_hw_input(): array {
    $hw = trim(str_replace("\r", '', (string)arg('homework')));
    if (mb_strlen($hw, 'UTF-8') > 5000) fail('Домашнее задание слишком длинное (до 5000 символов)');
    $due = (string)arg('hw_due');
    if ($due !== '' && !preg_match('/^\d{4}-\d{2}-\d{2}$/', $due)) fail('Неверная дата');
    return [$hw, clean_tasks(arg('hw_tasks', [])), $due];
}
function save_info(int $id, string $hw, array $tasks, string $due, ?array $sched): void {
    // $sched === null — расписание не трогаем. Прогресс и ответы ученика здесь не меняются никогда.
    $old = info_of($id);
    $changed = $hw !== $old['homework'] || $due !== $old['hw_due'] || $tasks !== $old['hw_tasks'];
    $hwSet = $changed ? (($hw === '' && !$tasks) ? 0 : time()) : $old['hw_set'];
    $hwDone = $changed ? 0 : $old['hw_done'];
    // просроченные задачи: срок старой домашки истёк, задача не решена и осталась в новой выдаче.
    // Если учитель только сдвинул срок (задачи те же) — новых просрочек не добавляем.
    $late = $old['hw_late'];
    if ($tasks !== $old['hw_tasks'] && $old['hw_due'] !== '' && $old['hw_due'] < date('Y-m-d'))
        $late = array_merge($late, hw_unsolved($id, $old['hw_tasks']));
    $late = array_values(array_intersect(array_unique($late), $tasks));
    $j = json_encode($sched ?? $old['schedule'], JSON_UNESCAPED_UNICODE);
    if (one('SELECT user_id FROM inf_student_info WHERE user_id = ?', [$id]))
        q('UPDATE inf_student_info SET schedule = ?, homework = ?, hw_tasks = ?, hw_late = ?, hw_due = ?, hw_set = ?, hw_done = ?, updated = ? WHERE user_id = ?', [$j, $hw, json_encode($tasks), json_encode($late), $due, $hwSet, $hwDone, time(), $id]);
    else
        q('INSERT INTO inf_student_info (user_id, schedule, homework, hw_tasks, hw_late, hw_due, hw_set, hw_done, updated) VALUES (?,?,?,?,?,?,?,?,?)', [$id, $j, $hw, json_encode($tasks), json_encode($late), $due, $hwSet, $hwDone, time()]);
}
function clean_schedule($s): array {
    $out = [];
    if (!is_array($s)) return $out;
    foreach (array_slice($s, 0, 14) as $x) {
        $d = (int)($x['day'] ?? 0); $tm = (string)($x['time'] ?? '');
        $dur = (int)($x['dur'] ?? 60);
        if ($d < 1 || $d > 7 || !preg_match('/^([01]\d|2[0-3]):[0-5]\d$/', $tm)) continue;
        $out[] = ['day' => $d, 'time' => $tm, 'dur' => max(15, min(240, $dur))];
    }
    usort($out, function ($a, $b) { return [$a['day'], $a['time']] <=> [$b['day'], $b['time']]; });
    return $out;
}

/* ---------- чат сайта: настройки, имена, теги, фильтр грубых слов ---------- */
const CHAT_TTL = 86400;   // сообщения живут сутки
const CHAT_MAX = 200;     // символов в сообщении
const CHAT_GAP = 3;       // секунд между сообщениями одного человека

function chat_short(string $name): string {           // «Имя Ф.», как в рейтинге
    $p = preg_split('/\s+/u', trim($name));
    return $p[0] . (isset($p[1]) ? ' ' . mb_substr($p[1], 0, 1, 'UTF-8') . '.' : '');
}
function chat_places(): array {                      // id ученика → место в топ-7 по монеткам (тег)
    $rows = q("SELECT u.id, SUM(c.amount) AS coins, MAX(c.created) AS last FROM inf_coins c
               JOIN inf_users u ON u.id = c.user_id WHERE u.role = 'student'
               GROUP BY u.id HAVING SUM(c.amount) > 0 ORDER BY coins DESC, last ASC LIMIT 7")->fetchAll();
    $m = [];
    foreach ($rows as $i => $r) $m[(int)$r['id']] = $i + 1;
    return $m;
}
function chat_bad_word(string $w): bool {
    $l = mb_strtolower($w, 'UTF-8');
    // латиница транслитом и английские ругательства
    if (preg_match('/^(?:blya|blja|bliat|huy|hui|xuy|xui|pizd|pidor|pidar|pidr|eba[tln]|zaeb|nahu[iy]|mudak|gandon|suka$)|fuck|shit|bitch/', $l)) return true;
    // похожие латинские буквы и цифры → кириллица, ё → е
    $c = strtr($l, ['ё' => 'е', 'a' => 'а', 'c' => 'с', 'e' => 'е', 'o' => 'о', 'p' => 'р', 'x' => 'х', 'y' => 'у', 'k' => 'к', 'm' => 'м',
        't' => 'т', 'h' => 'н', 'b' => 'в', '0' => 'о', '3' => 'з', '6' => 'б']);
    if (preg_match('/пизд|бляд|пид[оа]р|пидр|г[ао]ндон|залуп|шлюх|ублюд|муда[кч]|мудил|мудозв|хуесос|хуепл/u', $c)) return true;
    $pre = '(?:за|на|по|от|отъ|у|вы|до|из|изъ|раз|разъ|рас|при|про|пере|недо|объ|съ|подъ|долбо|вз|взъ|о|ни|под)?';
    return (bool)preg_match('/^(?:' . $pre . 'еб(?:[аеиклнорстуцыщ]|$)|' . $pre . 'ху[йеяюи]|бля(?!х)|сук(?:а|и|у|е|ой)$|сучар|педик|педер|(?:за|по|на|от|вы)?дроч)/u', $c);
}
function chat_text($s): string {                     // чистка: пробелы, длина, грубые слова → звёздочки
    if (!is_string($s)) fail('Пустое сообщение');
    $s = preg_replace('/[\x00-\x1F\x7F\x{200B}-\x{200F}\x{202A}-\x{202E}\x{2060}-\x{206F}\x{FEFF}]+/u', ' ', $s);
    $s = trim(preg_replace('/\s+/u', ' ', (string)$s));
    if ($s === '') fail('Пустое сообщение');
    if (mb_strlen($s, 'UTF-8') > CHAT_MAX) fail('Слишком длинно: не больше ' . CHAT_MAX . ' символов');
    return preg_replace_callback('/[\p{L}\p{N}]+/u', function ($m) {
        return chat_bad_word($m[0]) ? str_repeat('*', mb_strlen($m[0], 'UTF-8')) : $m[0];
    }, $s);
}

/* ---------- действия ---------- */
switch ($action) {

case 'health':
    $t = one("SELECT COUNT(*) AS n FROM inf_users WHERE role = 'teacher'");
    out(['ok' => true, 'php' => PHP_VERSION, 'db' => $MYSQL ? 'mysql' : 'sqlite', 'teacher' => (int)$t['n'] > 0, 'time' => time()]);

case 'me':
    $u = current_user();
    out(['ok' => true, 'user' => public_user($u), 'coins' => $u ? coins_total((int)$u['id']) : 0]);

case 'setup':
    // Первый вход учителя. Работает, только пока в базе нет ни одного учителя.
    need_post();
    $t = one("SELECT COUNT(*) AS n FROM inf_users WHERE role = 'teacher'");
    if ((int)$t['n'] > 0) fail('Учитель уже создан', 403);
    throttle('setup');
    $code = (string)arg('code');
    if (empty($CFG['setup_code']) || !hash_equals((string)$CFG['setup_code'], $code)) { attempt_failed('setup'); fail('Неверный код настройки', 403); }
    $login = norm_login((string)arg('login'));
    if (!valid_login($login)) fail('Логин: латиница, цифры, точка, дефис; от 2 до 32 символов');
    $pass = (string)arg('password');
    if (strlen($pass) < 8) fail('Пароль — не короче 8 символов');
    $name = clean_name(arg('name'));
    q('INSERT INTO inf_users (login, name, role, pass_hash, created_at) VALUES (?,?,?,?,?)',
        [$login, $name, 'teacher', password_hash($pass, PASSWORD_DEFAULT), time()]);
    $id = (int)$pdo->lastInsertId();
    start_session($id);
    out(['ok' => true, 'user' => ['id' => $id, 'login' => $login, 'name' => $name, 'role' => 'teacher']]);

case 'login':
    need_post();
    $login = norm_login((string)arg('login'));
    $pass = (string)arg('password');
    if ($login === '' || $pass === '') fail('Введите логин и пароль');
    throttle($login);
    $u = one('SELECT * FROM inf_users WHERE login = ?', [$login]);
    if (!$u || !password_verify($pass, $u['pass_hash'])) { attempt_failed($login); fail('Неверный логин или пароль', 401); }
    if (password_needs_rehash($u['pass_hash'], PASSWORD_DEFAULT))
        q('UPDATE inf_users SET pass_hash = ? WHERE id = ?', [password_hash($pass, PASSWORD_DEFAULT), $u['id']]);
    q('DELETE FROM inf_sessions WHERE expires < ?', [time()]);
    q('UPDATE inf_users SET last_seen = ? WHERE id = ?', [time(), $u['id']]);
    start_session((int)$u['id']);
    out(['ok' => true, 'user' => public_user($u)]);

case 'logout':
    need_post();
    $t = $_COOKIE[COOKIE] ?? '';
    if ($t !== '') q('DELETE FROM inf_sessions WHERE token = ?', [token_hash((string)$t)]);
    set_cookie('', 0);
    out(['ok' => true]);

case 'password':
    need_post();
    $u = need_user();
    $row = one('SELECT pass_hash FROM inf_users WHERE id = ?', [$u['id']]);
    throttle('pw' . $u['id']);
    if (!password_verify((string)arg('old'), $row['pass_hash'])) { attempt_failed('pw' . $u['id']); fail('Старый пароль неверный', 403); }
    $new = (string)arg('new');
    $min = $u['role'] === 'teacher' ? 8 : 4;
    if (strlen($new) < $min) fail('Новый пароль — не короче ' . $min . ' символов');
    // ученик выбрал пароль сам: учитель его уже не увидит (может задать новый)
    q('UPDATE inf_users SET pass_hash = ?, pass_enc = NULL WHERE id = ?', [password_hash($new, PASSWORD_DEFAULT), $u['id']]);
    out(['ok' => true]);

case 'progress_get':
    $u = need_user();
    $k = valid_key($_GET['key'] ?? '');
    $r = one('SELECT data, updated FROM inf_progress WHERE user_id = ? AND ckey = ?', [$u['id'], $k]);
    if ($r) award_coins((int)$u['id'], $k, json_decode($r['data'], true));
    out(['ok' => true, 'data' => $r ? obj_state(json_decode($r['data'], true)) : null, 'updated' => $r ? (int)$r['updated'] : 0, 'coins' => coins_total((int)$u['id'])]);

case 'progress_put':
    need_post();
    $u = need_user();
    $k = valid_key(arg('key'));
    $data = arg('data', null);
    if (!is_array($data)) fail('Нет данных');
    $reset = !empty($IN['reset']);
    $pdo->beginTransaction();
    $r = one('SELECT data, resets FROM inf_progress WHERE user_id = ? AND ckey = ?' . ($MYSQL ? ' FOR UPDATE' : ''), [$u['id'], $k]);
    $merged = ($r && !$reset) ? merge_state(json_decode($r['data'], true), $data) : $data;
    if (isset($merged['st']) && is_array($merged['st']) && !$merged['st']) $merged['st'] = new stdClass();
    $json = json_encode(obj_state($merged), JSON_UNESCAPED_UNICODE);
    if (strlen($json) > MAX_DATA) { $pdo->rollBack(); fail('Слишком много данных', 413); }
    if ($r) q('UPDATE inf_progress SET data = ?, updated = ?, resets = resets + ? WHERE user_id = ? AND ckey = ?', [$json, time(), $reset ? 1 : 0, $u['id'], $k]);
    else q('INSERT INTO inf_progress (user_id, ckey, data, updated, resets) VALUES (?,?,?,?,?)', [$u['id'], $k, $json, time(), $reset ? 1 : 0]);
    $gained = award_coins((int)$u['id'], $k, json_decode($json, true));
    $pdo->commit();
    out(['ok' => true, 'data' => json_decode($json), 'updated' => time(), 'gained' => $gained, 'coins' => coins_total((int)$u['id'])]);

case 'my_progress':
    $u = need_user();
    $rows = q('SELECT ckey, data, updated FROM inf_progress WHERE user_id = ?', [$u['id']])->fetchAll();
    $res = [];
    foreach ($rows as $r) {
        award_coins((int)$u['id'], $r['ckey'], json_decode($r['data'], true));  // прогресс, решённый до появления монеток
        $res[$r['ckey']] = ['data' => json_decode($r['data']), 'updated' => (int)$r['updated']];
    }
    $by = [];
    foreach (q('SELECT ckey, SUM(amount) AS s FROM inf_coins WHERE user_id = ? GROUP BY ckey', [$u['id']])->fetchAll() as $r) $by[$r['ckey']] = (int)$r['s'];
    out(['ok' => true, 'progress' => (object)$res, 'coins' => coins_total((int)$u['id']), 'coins_by' => (object)$by]);

case 'info_get':
    $u = need_user();
    out(['ok' => true] + info_of((int)$u['id']));

case 'hw_done':
    need_post();
    $u = need_user();
    $i = info_of((int)$u['id']);
    if ($i['homework'] === '' && !$i['hw_tasks']) fail('Домашнее задание не задано');
    q('UPDATE inf_student_info SET hw_done = ? WHERE user_id = ?', [arg('done', false) ? time() : 0, $u['id']]);
    out(['ok' => true] + info_of((int)$u['id']));

case 'info_set':
    // Учитель задаёт расписание и домашку ученику
    need_post();
    need_teacher();
    $id = (int)arg('id');
    if (!one("SELECT id FROM inf_users WHERE id = ? AND role = 'student'", [$id])) fail('Ученик не найден', 404);
    [$hw, $tasks, $due] = clean_hw_input();
    $tasks = hw_keep_new($id, $tasks, info_of($id)['hw_tasks']);
    save_info($id, $hw, $tasks, $due, clean_schedule(arg('schedule', [])));
    out(['ok' => true] + info_of($id));

case 'skills_set':
    // Учитель отмечает, как ученику даётся задание ЕГЭ: g — хорошо, y — так себе, r — не пройдено, '' — снять отметку
    need_post();
    need_teacher();
    $id = (int)arg('id');
    if (!one("SELECT id FROM inf_users WHERE id = ? AND role = 'student'", [$id])) fail('Ученик не найден', 404);
    $n = (int)arg('n');
    $v = (string)arg('v');
    if ($n < 1 || $n > 27 || !in_array($v, ['', 'g', 'y', 'r'], true)) fail('Неверная отметка');
    $pdo->beginTransaction();
    $r = one('SELECT skills FROM inf_student_info WHERE user_id = ?' . ($MYSQL ? ' FOR UPDATE' : ''), [$id]);
    $sk = $r && $r['skills'] ? (json_decode($r['skills'], true) ?: []) : [];
    if ($v === '') unset($sk[(string)$n]); else $sk[(string)$n] = $v;
    $j = json_encode((object)$sk);
    if ($r) q('UPDATE inf_student_info SET skills = ? WHERE user_id = ?', [$j, $id]);
    else q('INSERT INTO inf_student_info (user_id, skills, updated) VALUES (?,?,?)', [$id, $j, time()]);
    $pdo->commit();
    out(['ok' => true, 'skills' => (object)$sk]);

case 'fires':
    // сколько учеников отметили задачи огоньком (видно всем) и какие отметил сам вошедший
    $keys = array_values(array_unique(array_filter(explode(',', (string)($_GET['keys'] ?? '')))));
    if (!$keys || count($keys) > 30) fail('Неверные ключи');
    foreach ($keys as $k) valid_key($k);
    $in = implode(',', array_fill(0, count($keys), '?'));
    $counts = [];
    foreach (q("SELECT f.ckey, f.sid, COUNT(*) AS n FROM inf_fires f JOIN inf_users u ON u.id = f.user_id AND u.role = 'student'
                WHERE f.ckey IN ($in) GROUP BY f.ckey, f.sid", $keys)->fetchAll() as $r) $counts[$r['ckey']][$r['sid']] = (int)$r['n'];
    $mine = [];
    $u = current_user();
    if ($u) foreach (q("SELECT ckey, sid FROM inf_fires WHERE user_id = ? AND ckey IN ($in)", array_merge([$u['id']], $keys))->fetchAll() as $r) $mine[$r['ckey']][] = $r['sid'];
    foreach ($counts as $ck => $a) $counts[$ck] = (object)$a;
    out(['ok' => true, 'counts' => (object)$counts, 'mine' => (object)$mine]);

case 'fire_set':
    need_post();
    $u = need_user();
    if ($u['role'] !== 'student') fail('Огоньки ставят ученики', 403);
    $k = valid_key(arg('key'));
    $sid = (string)arg('sid');
    if (!preg_match('/^[0-9a-z.]{1,16}\/[a-z0-9]{1,8}$/', $sid)) fail('Неверная задача');
    if (arg('on', false)) q(($MYSQL ? 'INSERT IGNORE' : 'INSERT OR IGNORE') . ' INTO inf_fires (user_id, ckey, sid, created) VALUES (?,?,?,?)', [$u['id'], $k, $sid, time()]);
    else q('DELETE FROM inf_fires WHERE user_id = ? AND ckey = ? AND sid = ?', [$u['id'], $k, $sid]);
    $n = one("SELECT COUNT(*) AS n FROM inf_fires f JOIN inf_users u ON u.id = f.user_id AND u.role = 'student' WHERE f.ckey = ? AND f.sid = ?", [$k, $sid]);
    out(['ok' => true, 'n' => (int)$n['n'], 'on' => (bool)arg('on', false)]);

case 'fires_top':
    // учителю: какие задачи ученики отметили сложными и кто именно
    need_teacher();
    $rows = q("SELECT f.ckey, f.sid, f.user_id, f.created FROM inf_fires f JOIN inf_users u ON u.id = f.user_id AND u.role = 'student' ORDER BY f.created DESC")->fetchAll();
    $agg = [];
    foreach ($rows as $r) {
        $id = $r['ckey'] . '|' . $r['sid'];
        if (!isset($agg[$id])) $agg[$id] = ['ckey' => $r['ckey'], 'sid' => $r['sid'], 'users' => [], 'last' => (int)$r['created']];
        $agg[$id]['users'][] = (int)$r['user_id'];
    }
    out(['ok' => true, 'fires' => array_values($agg)]);

case 'hw_assign':
    // Учитель выдаёт одну домашку сразу нескольким ученикам (группе). Расписание и ответы учеников не трогаются.
    need_post();
    need_teacher();
    $ids = arg('ids', []);
    if (!is_array($ids)) fail('Не выбраны ученики');
    $ids = array_values(array_unique(array_map('intval', $ids)));
    if (!$ids) fail('Выберите хотя бы одного ученика');
    if (count($ids) > 300) fail('Слишком много учеников за раз');
    [$hw, $tasks, $due] = clean_hw_input();
    $add = arg('mode') === 'add';
    if (!$add && $hw === '' && !$tasks) fail('Выберите задачи или напишите задание словами');
    $done = 0;
    foreach ($ids as $id) {
        if (!one("SELECT id FROM inf_users WHERE id = ? AND role = 'student'", [$id])) continue;
        if ($add) {
            // добавить к текущей домашке: задачи объединяются, текст дописывается с новой строки
            $o = info_of($id);
            // срок прошлой домашки истёк: решённые задачи из неё убираем, нерешённые остаются долгом
            if ($o['hw_due'] !== '' && $o['hw_due'] < date('Y-m-d')) {
                $o['hw_tasks'] = hw_unsolved($id, $o['hw_tasks']);
                if ($o['hw_done']) $o['homework'] = '';
            }
            $t = clean_tasks(array_merge(hw_unsolved($id, $o['hw_tasks']), hw_unsolved($id, $tasks)));
            $x = $o['homework'] === '' ? $hw : ($hw === '' || strpos($o['homework'], $hw) !== false ? $o['homework'] : $o['homework'] . "\n\n" . $hw);
            if (mb_strlen($x, 'UTF-8') > 5000) $x = mb_substr($x, 0, 5000, 'UTF-8');
            save_info($id, $x, $t, $due !== '' ? $due : $o['hw_due'], null);
        } else save_info($id, $hw, hw_keep_new($id, $tasks, info_of($id)['hw_tasks']), $due, null);
        $done++;
    }
    out(['ok' => true, 'count' => $done]);

/* ----- закрытые материалы ----- */
case 'materials':
    // список вариантов для кабинета и выбора домашки
    need_user();
    $list = [];
    foreach (q('SELECT mid, catalog FROM inf_materials ORDER BY created DESC')->fetchAll() as $r) {
        $c = json_decode($r['catalog'], true); if (!$c) continue;
        $c['mid'] = $r['mid']; $list[] = $c;
    }
    out(['ok' => true, 'materials' => $list]);

case 'material':
    need_user();
    $m = valid_mid($_GET['m'] ?? '');
    $r = one('SELECT course FROM inf_materials WHERE mid = ?', [$m]);
    if (!$r) fail('Вариант не найден', 404);
    header('Content-Type: application/json; charset=utf-8');
    echo '{"ok":true,"course":' . $r['course'] . '}'; exit;

case 'mfile':
    // файл или картинка варианта; отдаётся только вошедшим
    need_user();
    $m = valid_mid($_GET['m'] ?? '');
    $f = (string)($_GET['f'] ?? '');
    if (!valid_mname($f)) fail('Неверное имя файла', 400);
    $parts = q('SELECT part, LENGTH(data) AS n FROM inf_mfiles WHERE mid = ? AND name = ? ORDER BY part', [$m, $f])->fetchAll();
    if (!$parts) fail('Файл не найден', 404);
    // ETag по числу кусков и размеру: повторное открытие без загрузки (304), клиенту сразу известен размер
    $total = 0; foreach ($parts as $p) $total += (int)$p['n'];
    $etag = '"' . substr(md5($m . '|' . $f . '|' . count($parts) . '|' . $total), 0, 20) . '"';
    header('ETag: ' . $etag);
    if (($_SERVER['HTTP_IF_NONE_MATCH'] ?? '') === $etag) { header('Cache-Control: private, max-age=86400'); http_response_code(304); exit; }
    header('Content-Length: ' . $total);
    $ext = strtolower(pathinfo($f, PATHINFO_EXTENSION));
    $types = ['png' => 'image/png', 'jpg' => 'image/jpeg', 'txt' => 'text/plain; charset=utf-8', 'ods' => 'application/vnd.oasis.opendocument.spreadsheet',
              'xlsx' => 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'xls' => 'application/vnd.ms-excel', 'csv' => 'text/csv',
              'docx' => 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'pdf' => 'application/pdf', 'odt' => 'application/vnd.oasis.opendocument.text'];
    header('Content-Type: ' . ($types[$ext] ?? 'application/octet-stream'));
    header('Cache-Control: private, max-age=86400');
    $dn = (string)($_GET['n'] ?? '');  // имя файла при скачивании (например, 24.txt вместо v1-24.txt)
    if (!preg_match('/^[\w][\w.\-]{0,60}$/u', $dn) || strtolower(pathinfo($dn, PATHINFO_EXTENSION)) !== $ext) $dn = basename($f);
    if (strpos($f, 'files/') === 0) header("Content-Disposition: attachment; filename*=UTF-8''" . rawurlencode($dn));
    while (ob_get_level()) ob_end_clean();
    foreach ($parts as $p) { $r = one('SELECT data FROM inf_mfiles WHERE mid = ? AND name = ? AND part = ?', [$m, $f, (int)$p['part']]); echo $r['data']; flush(); }
    exit;

case 'material_put':
    // учитель загружает вариант: manifest.json из папки, собранной tools/variant_bundle.py
    need_post();
    need_teacher();
    $m = valid_mid(arg('mid'));
    $title = mb_substr(trim((string)arg('title')), 0, 200, 'UTF-8');
    $course = arg('course', null); $cat = arg('catalog', null);
    if ($title === '' || !is_array($course) || !is_array($cat) || empty($cat['key'])) fail('Неверный файл manifest.json');
    valid_key(substr((string)$cat['key'], 0, 64));
    $cj = json_encode($course, JSON_UNESCAPED_UNICODE); $kj = json_encode($cat, JSON_UNESCAPED_UNICODE);
    if (one('SELECT mid FROM inf_materials WHERE mid = ?', [$m]))
        q('UPDATE inf_materials SET title = ?, course = ?, catalog = ?, updated = ? WHERE mid = ?', [$title, $cj, $kj, time(), $m]);
    else
        q('INSERT INTO inf_materials (mid, title, course, catalog, created, updated) VALUES (?,?,?,?,?,?)', [$m, $title, $cj, $kj, time(), time()]);
    out(['ok' => true]);

case 'mfile_put':
    // кусок файла варианта (тело запроса — байты файла)
    need_post();
    need_teacher();
    $m = valid_mid($_GET['m'] ?? '');
    $f = (string)($_GET['f'] ?? '');
    $part = (int)($_GET['part'] ?? -1);
    if (!valid_mname($f) || $part < 0 || $part > 500) fail('Неверное имя файла');
    if (!one('SELECT mid FROM inf_materials WHERE mid = ?', [$m])) fail('Сначала загрузите manifest.json', 404);
    if ($part === 0) q('DELETE FROM inf_mfiles WHERE mid = ? AND name = ?', [$m, $f]);
    $s = $pdo->prepare('INSERT INTO inf_mfiles (mid, name, part, data) VALUES (?,?,?,?)');
    $s->bindValue(1, $m); $s->bindValue(2, $f); $s->bindValue(3, $part, PDO::PARAM_INT); $s->bindValue(4, (string)$raw, PDO::PARAM_LOB);
    $s->execute();
    out(['ok' => true, 'bytes' => strlen((string)$raw)]);

case 'material_delete':
    need_post();
    need_teacher();
    $m = valid_mid(arg('mid'));
    q('DELETE FROM inf_mfiles WHERE mid = ?', [$m]);
    q('DELETE FROM inf_materials WHERE mid = ?', [$m]);
    out(['ok' => true]);

case 'leaderboard':
    // Топ-7 учеников по монеткам. Ученикам — имя и первая буква фамилии, учителю — полностью.
    $u = need_user();
    $teacher = $u['role'] === 'teacher';
    $rows = q("SELECT u.id, u.name, SUM(c.amount) AS coins, MAX(c.created) AS last FROM inf_coins c
               JOIN inf_users u ON u.id = c.user_id WHERE u.role = 'student'
               GROUP BY u.id, u.name HAVING SUM(c.amount) > 0 ORDER BY coins DESC, last ASC")->fetchAll();
    $short = function ($name) {
        $p = preg_split('/\s+/u', trim($name));
        return $p[0] . (isset($p[1]) ? ' ' . mb_substr($p[1], 0, 1, 'UTF-8') . '.' : '');
    };
    $list = []; $me = null;
    foreach ($rows as $i => $r) {
        $item = ['place' => $i + 1, 'name' => $teacher ? $r['name'] : $short($r['name']), 'coins' => (int)$r['coins'], 'me' => (int)$r['id'] === (int)$u['id']];
        if ($i < 7) $list[] = $item;
        if ($item['me']) $me = $item;
    }
    if (!$me && !$teacher) $me = ['place' => null, 'name' => $short($u['name']), 'coins' => coins_total((int)$u['id']), 'me' => true];
    out(['ok' => true, 'top' => $list, 'me' => $me, 'total' => count($rows)]);

/* ---------- чат сайта: пишут и читают только вошедшие, сообщения живут сутки ---------- */
case 'chat':
    // Новые сообщения после ?after=<id>; без after — последние 20 за сутки.
    $u = need_user();
    $after = max(0, (int)($_GET['after'] ?? 0));
    $since = time() - CHAT_TTL;
    $sel = 'SELECT c.id, c.user_id, c.text, c.created, u.name, u.role FROM inf_chat c JOIN inf_users u ON u.id = c.user_id';
    $rows = $after > 0
        ? q("$sel WHERE c.id > ? AND c.created > ? ORDER BY c.id ASC LIMIT 50", [$after, $since])->fetchAll()
        : array_reverse(q("$sel WHERE c.created > ? ORDER BY c.id DESC LIMIT 20", [$since])->fetchAll());
    $places = $rows ? chat_places() : [];
    $msgs = [];
    foreach ($rows as $r) {
        $uid = (int)$r['user_id']; $t = $r['role'] === 'teacher';
        $msgs[] = ['id' => (int)$r['id'], 'name' => $t ? $r['name'] : chat_short($r['name']), 'tag' => $t ? 'teacher' : ($places[$uid] ?? 0),
            'text' => $r['text'], 'ts' => (int)$r['created'], 'me' => $uid === (int)$u['id']];
    }
    out(['ok' => true, 'msgs' => $msgs, 'now' => time()]);

case 'chat_send':
    need_post();
    $u = need_user();
    $b = one('SELECT chat_ban FROM inf_users WHERE id = ?', [$u['id']]);
    if ($b && (int)$b['chat_ban']) fail('Вы заблокированы в чате', 403);
    $text = chat_text(arg('text'));
    $last = one('SELECT created, text FROM inf_chat WHERE user_id = ? ORDER BY id DESC LIMIT 1', [$u['id']]);
    if ($last && (int)$last['created'] > time() - CHAT_GAP) fail('Не так быстро: подожди пару секунд', 429);
    if ($last && $last['text'] === $text && (int)$last['created'] > time() - 60) fail('Это сообщение уже отправлено', 429);
    q('DELETE FROM inf_chat WHERE created < ?', [time() - CHAT_TTL]);
    q('INSERT INTO inf_chat (user_id, text, created) VALUES (?,?,?)', [$u['id'], $text, time()]);
    out(['ok' => true, 'id' => (int)$pdo->lastInsertId()]);

/* ----- кабинет учителя ----- */
case 'students':
    need_teacher();
    $rows = q("SELECT u.id, u.login, u.name, u.note, u.cat, u.grade, u.courses, u.chat_ban, u.created_at, u.last_seen, COALESCE(c.s, 0) AS coins FROM inf_users u
               LEFT JOIN (SELECT user_id, SUM(amount) AS s FROM inf_coins GROUP BY user_id) c ON c.user_id = u.id
               WHERE u.role = 'student' ORDER BY u.name")->fetchAll();
    foreach ($rows as &$r) { foreach (['id','grade','chat_ban','created_at','last_seen','coins'] as $f) $r[$f] = (int)$r[$f]; $r['courses'] = courses_list($r['courses']); $r['info'] = info_of($r['id']); $r['info']['hw_prog'] = hw_progress($r['id'], $r['info']['hw_tasks']); }
    out(['ok' => true, 'students' => $rows]);

case 'student_solved':
    // учителю: какие задачи ученик уже решил (для выбора домашки — решённые не выдаются)
    need_teacher();
    $id = (int)($_GET['id'] ?? 0);
    if (!one("SELECT id FROM inf_users WHERE id = ? AND role = 'student'", [$id])) fail('Ученик не найден', 404);
    $m = [];
    foreach (solved_map($id) as $k => $a) $m[$k] = $a;
    out(['ok' => true, 'solved' => (object)$m]);

case 'student_progress':
    // учителю: весь прогресс ученика по всем курсам сразу (карточка «Прогресс»)
    need_teacher();
    $id = (int)($_GET['id'] ?? 0);
    if (!one("SELECT id FROM inf_users WHERE id = ? AND role = 'student'", [$id])) fail('Ученик не найден', 404);
    $res = [];
    foreach (q('SELECT ckey, data, updated FROM inf_progress WHERE user_id = ?', [$id])->fetchAll() as $r) {
        $d = json_decode($r['data'], true);
        $st = is_array($d) && isset($d['st']) && is_array($d['st']) ? $d['st'] : [];
        if (!is_array($st)) $st = [];
        $res[$r['ckey']] = ['st' => (object)$st, 'updated' => (int)$r['updated']];
    }
    $solved = [];  // когда задача была решена впервые (время монетки)
    foreach (q('SELECT ckey, sid, created FROM inf_coins WHERE user_id = ? ORDER BY created', [$id])->fetchAll() as $c)
        if (!isset($solved[$c['ckey'] . '|' . $c['sid']])) $solved[$c['ckey'] . '|' . $c['sid']] = (int)$c['created'];
    out(['ok' => true, 'progress' => (object)$res, 'solved' => (object)$solved]);

case 'student_create':
    need_post();
    need_teacher();
    $name = clean_name(arg('name'));
    $login = norm_login((string)arg('login'));
    if ($login === '') $login = make_login($name);
    elseif (!valid_login($login)) fail('Логин: латиница, цифры, точка, дефис; от 2 до 32 символов');
    elseif (one('SELECT id FROM inf_users WHERE login = ?', [$login])) fail('Такой логин уже занят');
    $note = mb_substr(trim((string)arg('note')), 0, 200, 'UTF-8');
    $cat = clean_cat(arg('cat'));
    $pass = make_password();
    q('INSERT INTO inf_users (login, name, role, pass_hash, note, cat, created_at) VALUES (?,?,?,?,?,?,?)',
        [$login, $name, 'student', password_hash($pass, PASSWORD_DEFAULT), $note, $cat, time()]);
    $newId = (int)$pdo->lastInsertId();
    q('UPDATE inf_users SET pass_enc = ? WHERE id = ?', [pw_seal($pass), $newId]);
    out(['ok' => true, 'student' => ['id' => $newId, 'login' => $login, 'name' => $name, 'note' => $note, 'cat' => $cat], 'password' => $pass]);

case 'coins_add':
    // Учитель вручную начисляет (или списывает) монетки ученику
    need_post();
    need_teacher();
    $id = (int)arg('id');
    $amount = (int)arg('amount');
    if (!one("SELECT id FROM inf_users WHERE id = ? AND role = 'student'", [$id])) fail('Ученик не найден', 404);
    if ($amount === 0 || abs($amount) > 1000) fail('Укажите число от −1000 до 1000, кроме нуля');
    $sid = 'b' . time() . bin2hex(random_bytes(4));
    q('INSERT INTO inf_coins (user_id, ckey, sid, amount, created) VALUES (?,?,?,?,?)', [$id, 'bonus', $sid, $amount, time()]);
    out(['ok' => true, 'coins' => coins_total($id)]);

case 'student_ban':
    // Бан в чате сайта: ban=1 — ученик больше не может писать, ban=0 — снять. Прогресса не касается.
    need_post();
    need_teacher();
    $id = (int)arg('id');
    if (!one("SELECT id FROM inf_users WHERE id = ? AND role = 'student'", [$id])) fail('Ученик не найден', 404);
    $ban = arg('ban') ? 1 : 0;
    q('UPDATE inf_users SET chat_ban = ? WHERE id = ?', [$ban, $id]);
    out(['ok' => true, 'chat_ban' => $ban]);

case 'student_update':
    need_post();
    need_teacher();
    $id = (int)arg('id');
    if (!one("SELECT id FROM inf_users WHERE id = ? AND role = 'student'", [$id])) fail('Ученик не найден', 404);
    q('UPDATE inf_users SET name = ?, note = ? WHERE id = ?', [clean_name(arg('name')), mb_substr(trim((string)arg('note')), 0, 200, 'UTF-8'), $id]);
    global $IN;
    if (array_key_exists('cat', $IN)) q('UPDATE inf_users SET cat = ? WHERE id = ?', [clean_cat(arg('cat')), $id]);
    if (array_key_exists('grade', $IN)) q('UPDATE inf_users SET grade = ? WHERE id = ?', [clean_grade(arg('grade')), $id]);
    if (array_key_exists('courses', $IN)) q('UPDATE inf_users SET courses = ? WHERE id = ?', [clean_courses(arg('courses')), $id]);
    out(['ok' => true]);

case 'students_move':
    // Перенос учеников в категорию и/или класс. Меняет только эти два поля.
    need_post();
    need_teacher();
    global $IN;
    $ids = arg('ids', []);
    if (!is_array($ids) || !$ids) fail('Не выбраны ученики');
    $ids = array_slice(array_values(array_unique(array_map('intval', $ids))), 0, 300);
    $setCat = array_key_exists('cat', $IN); $setGrp = array_key_exists('note', $IN);
    if (!$setCat && !$setGrp) fail('Нечего менять');
    $cat = clean_cat(arg('cat')); $grp = mb_substr(trim((string)arg('note')), 0, 200, 'UTF-8');
    $n = 0;
    foreach ($ids as $id) {
        if (!one("SELECT id FROM inf_users WHERE id = ? AND role = 'student'", [$id])) continue;
        if ($setCat) q('UPDATE inf_users SET cat = ? WHERE id = ?', [$cat, $id]);
        if ($setGrp) q('UPDATE inf_users SET note = ? WHERE id = ?', [$grp, $id]);
        $n++;
    }
    out(['ok' => true, 'count' => $n]);

case 'student_reset':
    need_post();
    need_teacher();
    $id = (int)arg('id');
    $s = one("SELECT id, login FROM inf_users WHERE id = ? AND role = 'student'", [$id]);
    if (!$s) fail('Ученик не найден', 404);
    $pass = make_password();
    q('UPDATE inf_users SET pass_hash = ?, pass_enc = ? WHERE id = ?', [password_hash($pass, PASSWORD_DEFAULT), pw_seal($pass), $id]);
    q('DELETE FROM inf_sessions WHERE user_id = ?', [$id]);
    out(['ok' => true, 'login' => $s['login'], 'password' => $pass]);

case 'student_password_show':
    // учитель смотрит пароль ученика (если он сохранён); null — пароль неизвестен, можно задать новый
    need_post();
    need_teacher();
    $id = (int)arg('id');
    $s = one("SELECT login, name, pass_enc FROM inf_users WHERE id = ? AND role = 'student'", [$id]);
    if (!$s) fail('Ученик не найден', 404);
    out(['ok' => true, 'login' => $s['login'], 'password' => pw_open($s['pass_enc'])]);

case 'student_password_set':
    // учитель задаёт ученику конкретный пароль; ученик разлогинивается на всех устройствах
    need_post();
    need_teacher();
    $id = (int)arg('id');
    $s = one("SELECT login FROM inf_users WHERE id = ? AND role = 'student'", [$id]);
    if (!$s) fail('Ученик не найден', 404);
    $pass = (string)arg('password');
    if (mb_strlen($pass, 'UTF-8') < 4 || mb_strlen($pass, 'UTF-8') > 64) fail('Пароль: от 4 до 64 символов');
    if (trim($pass) !== $pass) fail('Уберите пробелы в начале и в конце пароля');
    q('UPDATE inf_users SET pass_hash = ?, pass_enc = ? WHERE id = ?', [password_hash($pass, PASSWORD_DEFAULT), pw_seal($pass), $id]);
    q('DELETE FROM inf_sessions WHERE user_id = ?', [$id]);
    out(['ok' => true, 'login' => $s['login'], 'password' => $pass]);

case 'student_delete':
    need_post();
    need_teacher();
    $id = (int)arg('id');
    if (!one("SELECT id FROM inf_users WHERE id = ? AND role = 'student'", [$id])) fail('Ученик не найден', 404);
    q('DELETE FROM inf_progress WHERE user_id = ?', [$id]);
    q('DELETE FROM inf_coins WHERE user_id = ?', [$id]);
    q('DELETE FROM inf_student_info WHERE user_id = ?', [$id]);
    q('DELETE FROM inf_sessions WHERE user_id = ?', [$id]);
    q('DELETE FROM inf_users WHERE id = ?', [$id]);
    out(['ok' => true]);

case 'class_progress':
    need_teacher();
    $k = valid_key($_GET['key'] ?? '');
    $rows = q("SELECT p.user_id, p.data, p.updated, p.resets FROM inf_progress p JOIN inf_users u ON u.id = p.user_id
               WHERE p.ckey = ? AND u.role = 'student'", [$k])->fetchAll();
    $res = [];
    foreach ($rows as $r) $res[(string)$r['user_id']] = ['data' => json_decode($r['data']), 'updated' => (int)$r['updated'], 'resets' => (int)$r['resets']];
    out(['ok' => true, 'progress' => (object)$res]);


case 'trip_apply':
    need_post();
    // ловушка для ботов: человек этого поля не видит и не заполнит
    if (trip_clean(arg('site'), 80) !== '') out(['ok' => true, 'saved' => true]);
    $since = time() - 3600;
    q('DELETE FROM inf_trips WHERE created < ?', [time() - 86400 * 400]);
    $ip = client_ip();
    $n = one('SELECT COUNT(*) AS n FROM inf_trips WHERE ip = ? AND created > ?', [$ip, $since]);
    if ((int)$n['n'] >= 5) fail('С этого устройства уже отправлено несколько заявок. Если нужно добавить ещё, напишите нам — контакт указан на странице.', 429);
    $kid = trip_clean(arg('surname'), 60) . ' ' . trip_clean(arg('name'), 60) . ' ' . trip_clean(arg('patronymic'), 60);
    $kid = trim(preg_replace('/\s+/u', ' ', $kid));
    if (mb_strlen($kid) < 3) fail('Напишите, пожалуйста, фамилию и имя ученика');
    $parent = trim(preg_replace('/\s+/u', ' ', trip_clean(arg('psurname'), 60) . ' ' . trip_clean(arg('pname'), 60)));
    if (mb_strlen($parent) < 3) fail('Напишите, пожалуйста, фамилию и имя родителя');
    $phone = trip_phone((string)arg('phone'));
    if ($phone === '') fail('Проверьте телефон: нужен российский номер, например +7 916 123-45-67');
    $grade = (int)arg('grade');
    if ($grade < 3 || $grade > 8) fail('Выберите класс ученика: с 3 по 8');
    $profile = trip_clean(arg('profile'), 16);
    if ($profile === '') $profile = 'later'; // профиль необязателен: решим вместе с родителями
    if (!in_array($profile, ['science', 'pomory', 'later'], true)) $profile = 'later';
    $note = trip_clean(arg('note'), 700);
    $agree = arg('agree') ? 1 : 0;
    if (!$agree) fail('Отметьте, пожалуйста, что вы ознакомились с программой и условиями');
    q('INSERT INTO inf_trips (kid, parent, phone, grade, profile, note, agree, created, ip)
       VALUES (?,?,?,?,?,?,?,?,?)',
      [$kid, $parent, $phone, $grade, $profile, $note, 1, time(), mb_substr($ip, 0, 64)]);
    out(['ok' => true, 'saved' => true, 'id' => (int)$pdo->lastInsertId()]);

case 'trips':
    need_teacher();
    $rows = q('SELECT id, kid, parent, phone, grade, profile, note, created FROM inf_trips ORDER BY created DESC')->fetchAll();
    foreach ($rows as &$r) { $r['id'] = (int)$r['id']; $r['grade'] = (int)$r['grade']; $r['created'] = (int)$r['created']; }
    out(['ok' => true, 'trips' => $rows]);

case 'trip_delete':
    need_post();
    need_teacher();
    $id = (int)arg('id');
    q('DELETE FROM inf_trips WHERE id = ?', [$id]);
    out(['ok' => true]);

default:
    fail('Неизвестное действие', 404);
}

function trip_clean($v, int $max): string {
    $v = preg_replace('/[\x00-\x1F\x7F]+/u', ' ', (string)$v);
    return mb_substr(trim($v), 0, $max, 'UTF-8');
}
function trip_phone(string $p): string {
    $d = preg_replace('/\D+/', '', $p);
    if (strlen($d) === 11 && $d[0] === '8') $d = '7' . substr($d, 1);
    elseif (strlen($d) === 10) $d = '7' . $d;
    if (strlen($d) !== 11 || $d[0] !== '7') return '';
    return '+' . $d;
}
