<?php
declare(strict_types=1);

// Prueba los endpoints de favoritos y "no me gusta" de verdad, con una base SQLite
// temporal en lugar de MySQL (nunca toca la base real).
//   php infinityfree/tests/favoritos.test.php
//   (Windows sin php.ini: php -d extension_dir=ext -d extension=pdo_sqlite ...)
if (!extension_loaded('pdo_sqlite')) {
    fwrite(STDERR, "SALTADA: falta la extension pdo_sqlite\n");
    exit(getenv('CI') ? 1 : 0);
}

$tmp = sys_get_temp_dir() . '/favoritos_' . bin2hex(random_bytes(4));
mkdir($tmp);
$api = __DIR__ . '/../api';
foreach (['favoritos_tabla', 'guardar_favorito', 'get_favoritos', 'no_me_gusta_tabla', 'guardar_no_me_gusta', 'get_no_me_gusta'] as $f) {
    copy("$api/$f.php", "$tmp/$f.php");
}
// bootstrap de mentiras: misma interfaz, SQLite y el cuerpo por variable de entorno
file_put_contents("$tmp/bootstrap.php", <<<'PHP'
<?php
declare(strict_types=1);
final class PdoPrueba extends PDO
{
    private static function sql(string $q): string
    {
        $q = str_replace('INSERT IGNORE', 'INSERT OR IGNORE', $q);
        return (string) preg_replace('/\) ENGINE=.*$/s', ')', $q);
    }
    public function exec(string $q): int|false { return parent::exec(self::sql($q)); }
    public function prepare(string $q, array $o = []): PDOStatement|false { return parent::prepare(self::sql($q), $o); }
}
function db(): PDO
{
    return new PdoPrueba('sqlite:' . __DIR__ . '/base.sqlite', null, null, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
}
function require_token(): void {}
function json_input(): array { return json_decode((string) getenv('CUERPO'), true) ?: []; }
function json_response(array $d, int $c = 200): never { echo json_encode(['c' => $c] + $d); exit; }
PHP);

$fallas = 0;
$pide = static function (string $archivo, array $cuerpo = []) use ($tmp): array {
    putenv('CUERPO=' . json_encode($cuerpo));
    // sin php.ini (Windows), el proceso hijo tambien necesita saber donde esta la extension
    $ini = php_ini_loaded_file() ? '' : ' -d extension_dir=' . escapeshellarg((string) ini_get('extension_dir')) . ' -d extension=pdo_sqlite';
    return json_decode((string) shell_exec(escapeshellarg(PHP_BINARY) . $ini . ' ' . escapeshellarg("$tmp/$archivo.php")), true) ?? [];
};
$check = static function (string $que, bool $ok) use (&$fallas): void {
    echo ($ok ? '[OK ] ' : '[X  ] ') . $que . "\n";
    $fallas += $ok ? 0 : 1;
};

$check('sin tablas todavia: lista vacia', ($pide('get_favoritos')['recetas'] ?? null) === []);
$pide('guardar_favorito', ['id' => 'pollo_mole']);
$pide('guardar_favorito', ['id' => 'pollo_mole']);
$pide('guardar_favorito', ['id' => 'tacos_pechuga']);
$favs = $pide('get_favoritos')['recetas'] ?? [];
sort($favs);
$check('marcar dos veces no duplica', $favs === ['pollo_mole', 'tacos_pechuga']);
$pide('guardar_no_me_gusta', ['tipo' => 'receta', 'id' => 'pollo_mole']);
$check('un 👎 le quita el ❤️', $pide('get_favoritos')['recetas'] === ['tacos_pechuga']);
$pide('guardar_favorito', ['id' => 'pollo_mole']);
$check('y un ❤️ le quita el 👎', $pide('get_no_me_gusta')['recetas'] === []);
$pide('guardar_no_me_gusta', ['tipo' => 'alimento', 'id' => 'tacos_pechuga']);
$check('un alimento 👎 no toca los favoritos', in_array('tacos_pechuga', $pide('get_favoritos')['recetas'], true));
$pide('guardar_favorito', ['id' => 'tacos_pechuga', 'baja' => true]);
$check('quitar el ❤️', $pide('get_favoritos')['recetas'] === ['pollo_mole']);
$check('ids raros se rechazan (400)', ($pide('guardar_favorito', ['id' => "x'; DROP TABLE"])['c'] ?? 0) === 400
    && ($pide('guardar_favorito', [])['c'] ?? 0) === 400);

array_map('unlink', glob("$tmp/*") ?: []);
rmdir($tmp);
echo $fallas === 0 ? "RESULTADO: todas las pruebas pasaron.\n" : "RESULTADO: $fallas pruebas FALLARON.\n";
exit($fallas === 0 ? 0 : 1);
