<?php
/* Spark Studios business suite (Joseph, 2026-12-22: "a business suite … create digital cards and with every card created they
 * also get the matching letterhead and envelope file using our digital card agent"; price "equal $100 dollars in credits").
 *
 * One brand sheet (business, name, title, phone, email, website, address, slogan, two colors, logo, headshot) makes:
 *   - the digital business card: handed to App Planet's Card Designer agent as a paid design job (portal/design-jobs.php).
 *     Joseph approves every card in Admin → Designs before it goes out, as with every card order. Cards are hosted for good
 *     (golden rule: never disable a card).
 *   - a matching letterhead (print PDF + Word .docx to type letters in) and a #10 envelope (print PDF), made here at once.
 * 2 free change rounds: new details rebuild the letterhead and envelope, and the note goes to the card agent.
 * Files: studio-data/kit/<job id>/ (logo, photo), finished files in studio/m/ (long random names). */
declare(strict_types=1);

const ST_KIT_PRICE = 10000;          // credits ($100), fixed, shown before starting
const ST_KIT_CHANGES = 2;            // free change rounds
const ST_KIT_PORTAL_DEFAULT = '/home1/thrypjmy/public_html/appplanetusa/portal';
const ST_KIT_FIELDS = ['business' => 80, 'name' => 80, 'title' => 80, 'phone' => 40, 'email' => 120, 'website' => 120,
  'address' => 160, 'slogan' => 120, 'notes' => 1500,
  'instagram' => 150, 'tiktok' => 150, 'facebook' => 150, 'x' => 150, 'youtube' => 150, 'linkedin' => 150, 'pinterest' => 150, 'threads' => 150];
const ST_KIT_SOCIAL = ['instagram' => 'Instagram', 'tiktok' => 'TikTok', 'facebook' => 'Facebook', 'x' => 'X (Twitter)', 'youtube' => 'YouTube',
  'linkedin' => 'LinkedIn', 'pinterest' => 'Pinterest', 'threads' => 'Threads'];

function st_kit_dir(string $id): string { return st_dir('kit/' . preg_replace('/[^A-Za-z0-9]/', '', $id)); }
function st_kit_color(string $c, string $def): string { return preg_match('/^#[0-9a-fA-F]{6}$/', $c) ? strtolower($c) : $def; }
function st_kit_rgb(string $hex): array { return [hexdec(substr($hex, 1, 2)), hexdec(substr($hex, 3, 2)), hexdec(substr($hex, 5, 2))]; }

/** Clean brand sheet from the form. Returns [sheet, error]. */
function st_kit_sheet(array $in, array $old = []): array {
  $s = [];
  foreach (ST_KIT_FIELDS as $k => $max) {
    $v = (string)($in[$k] ?? ($old[$k] ?? ''));
    $v = $k === 'notes' ? trim(str_replace("\r", '', $v)) : trim(preg_replace('/\s+/', ' ', $v));
    $s[$k] = mb_substr(strip_tags($v), 0, $max);
  }
  if ($s['website'] !== '' && !preg_match('#^https?://#i', $s['website'])) $s['website'] = 'https://' . $s['website'];
  if ($s['website'] !== '' && !filter_var($s['website'], FILTER_VALIDATE_URL)) return [$s, 'Please check the website address.'];
  if ($s['email'] !== '' && !filter_var($s['email'], FILTER_VALIDATE_EMAIL)) return [$s, 'Please check the email address for the card.'];
  $s['c1'] = st_kit_color((string)($in['c1'] ?? ($old['c1'] ?? '')), '#1f3a68');
  $s['c2'] = st_kit_color((string)($in['c2'] ?? ($old['c2'] ?? '')), '#c9a227');
  $s['no_showcase'] = isset($in['no_showcase']) ? !empty($in['no_showcase']) && $in['no_showcase'] !== '0' : !empty($old['no_showcase']);
  $s['logo'] = $old['logo'] ?? ''; $s['photo'] = $old['photo'] ?? '';
  if (mb_strlen($s['business']) < 2 && mb_strlen($s['name']) < 2) return [$s, 'Please type your business name or your name.'];
  if ($s['phone'] === '' && $s['email'] === '') return [$s, 'Please add a phone number or an email for the card.'];
  return [$s, ''];
}

/** An uploaded logo or headshot (field name), saved in the kit folder. '' when none; string error starting with '!' when bad. */
function st_kit_upload(string $field, string $id): string {
  $f = $_FILES[$field] ?? null;
  if (!$f || ($f['error'] ?? UPLOAD_ERR_NO_FILE) === UPLOAD_ERR_NO_FILE) return '';
  if ($f['error'] !== UPLOAD_ERR_OK || $f['size'] > 8 * 1024 * 1024) return '!Please use a picture under 8 MB.';
  $info = @getimagesize($f['tmp_name']);
  if (!$info || !in_array($info[2], [IMAGETYPE_JPEG, IMAGETYPE_PNG], true)) return '!Please add the ' . ($field === 'logo' ? 'logo' : 'photo') . ' as a JPG or PNG.';
  $dest = st_kit_dir($id) . '/' . $field . '-' . substr(bin2hex(random_bytes(4)), 0, 8) . ($info[2] === IMAGETYPE_PNG ? '.png' : '.jpg');
  if (!@move_uploaded_file($f['tmp_name'], $dest) && !@copy($f['tmp_name'], $dest)) return '!That picture could not be saved. Please try again.';
  return $dest;
}

/* ---------- the print files ---------- */
function st_kit_pdf_text(string $s): string { $o = @iconv('UTF-8', 'windows-1252//TRANSLIT', $s); return $o === false ? preg_replace('/[^\x20-\x7e]/', '', $s) : $o; }
function st_kit_fpdf(): void {
  if (class_exists('FPDF')) return;
  $p = getenv('STUDIO_FPDF') ?: ST_FPDF_DEFAULT;
  require_once $p;
}
/** Contact lines in order (only the ones filled in). */
function st_kit_lines(array $s): array {
  $web = preg_replace('#^https?://(www\.)?#i', '', rtrim($s['website'], '/'));
  return array_values(array_filter([$s['phone'], $s['email'], $web, $s['address']], fn($x) => $x !== ''));
}
/** Logo drawn at (x, y) inside a box (inches), keeping its shape. Returns the width used. */
function st_kit_logo($pdf, string $logo, float $x, float $y, float $maxW, float $maxH): float {
  if ($logo === '' || !is_file($logo) || !($sz = @getimagesize($logo))) return 0.0;
  $r = $sz[0] / max(1, $sz[1]); $w = $maxW; $h = $w / $r; if ($h > $maxH) { $h = $maxH; $w = $h * $r; }
  try { $pdf->Image($logo, $x, $y + ($maxH - $h) / 2, $w, $h); } catch (Throwable $e) { return 0.0; }
  return $w;
}

function st_kit_letterhead_pdf(array $s, string $out): void {
  st_kit_fpdf();
  $pdf = new FPDF('P', 'in', 'Letter'); $pdf->SetMargins(0.9, 0.9, 0.9); $pdf->SetAutoPageBreak(false); $pdf->AddPage();
  $pdf->SetTitle(st_kit_pdf_text(($s['business'] ?: $s['name']) . ' letterhead'));
  [$r1, $g1, $b1] = st_kit_rgb($s['c1']); [$r2, $g2, $b2] = st_kit_rgb($s['c2']);
  $pdf->SetFillColor($r1, $g1, $b1); $pdf->Rect(0, 0, 8.5, 0.22, 'F');
  $pdf->SetFillColor($r2, $g2, $b2); $pdf->Rect(0, 0.22, 8.5, 0.05, 'F');
  $lw = st_kit_logo($pdf, $s['logo'], 0.9, 0.6, 1.5, 0.95);
  $tx = 0.9 + ($lw ? $lw + 0.25 : 0);
  $pdf->SetTextColor($r1, $g1, $b1); $pdf->SetFont('Helvetica', 'B', 20); $pdf->SetXY($tx, 0.68);
  $pdf->Cell(4.6 - ($tx - 0.9), 0.36, st_kit_pdf_text($s['business'] ?: $s['name']));
  if ($s['slogan'] !== '') { $pdf->SetTextColor(110, 110, 110); $pdf->SetFont('Helvetica', 'I', 10); $pdf->SetXY($tx, 1.05); $pdf->Cell(4.6 - ($tx - 0.9), 0.22, st_kit_pdf_text($s['slogan'])); }
  // Right column: the person and how to reach them.
  $pdf->SetFont('Helvetica', 'B', 10); $pdf->SetTextColor(40, 40, 40); $y = 0.62;
  if ($s['business'] !== '' && $s['name'] !== '') { $pdf->SetXY(4.6, $y); $pdf->Cell(3.0, 0.2, st_kit_pdf_text($s['name']), 0, 0, 'R'); $y += 0.2; }
  if ($s['title'] !== '') { $pdf->SetFont('Helvetica', '', 9); $pdf->SetTextColor(110, 110, 110); $pdf->SetXY(4.6, $y); $pdf->Cell(3.0, 0.18, st_kit_pdf_text($s['title']), 0, 0, 'R'); $y += 0.2; }
  $pdf->SetFont('Helvetica', '', 9); $pdf->SetTextColor(60, 60, 60);
  foreach (array_slice(st_kit_lines($s), 0, 3) as $l) { $pdf->SetXY(4.6, $y); $pdf->Cell(3.0, 0.18, st_kit_pdf_text($l), 0, 0, 'R'); $y += 0.18; }
  $pdf->SetDrawColor($r2, $g2, $b2); $pdf->SetLineWidth(0.015); $pdf->Line(0.9, 1.72, 7.6, 1.72);
  // Footer: everything on one line, so a printed letter always carries the details.
  $pdf->SetDrawColor($r1, $g1, $b1); $pdf->Line(0.9, 10.25, 7.6, 10.25);
  $pdf->SetFont('Helvetica', '', 8); $pdf->SetTextColor(100, 100, 100); $pdf->SetXY(0.9, 10.32);
  $pdf->Cell(6.7, 0.18, st_kit_pdf_text(implode('   ·   ', array_merge([$s['business'] ?: $s['name']], st_kit_lines($s)))), 0, 0, 'C');
  $pdf->SetFillColor($r1, $g1, $b1); $pdf->Rect(0, 10.85, 8.5, 0.15, 'F');
  $pdf->Output('F', $out);
}

function st_kit_envelope_pdf(array $s, string $out): void {
  st_kit_fpdf();
  $pdf = new FPDF('L', 'in', [4.125, 9.5]); $pdf->SetAutoPageBreak(false); $pdf->AddPage();
  $pdf->SetTitle(st_kit_pdf_text(($s['business'] ?: $s['name']) . ' envelope'));
  [$r1, $g1, $b1] = st_kit_rgb($s['c1']); [$r2, $g2, $b2] = st_kit_rgb($s['c2']);
  $pdf->SetFillColor($r1, $g1, $b1); $pdf->Rect(0.35, 0.35, 0.06, 1.05, 'F');
  $lw = st_kit_logo($pdf, $s['logo'], 0.55, 0.35, 0.9, 0.55);
  $tx = 0.55 + ($lw ? $lw + 0.15 : 0);
  $pdf->SetTextColor($r1, $g1, $b1); $pdf->SetFont('Helvetica', 'B', 11); $pdf->SetXY($tx, 0.38);
  $pdf->Cell(3.5, 0.2, st_kit_pdf_text($s['business'] ?: $s['name']));
  $pdf->SetTextColor(70, 70, 70); $pdf->SetFont('Helvetica', '', 8.5); $y = 0.6;
  if ($s['business'] !== '' && $s['name'] !== '') { $pdf->SetXY($tx, $y); $pdf->Cell(3.5, 0.16, st_kit_pdf_text($s['name'])); $y += 0.16; }
  foreach ($s['address'] !== '' ? array_map('trim', preg_split('/\s*[,;]\s*(?=\D)/', $s['address'], 3)) : [] as $l) { $pdf->SetXY($tx, $y); $pdf->Cell(3.5, 0.16, st_kit_pdf_text($l)); $y += 0.16; }
  if ($s['website'] !== '') { $pdf->SetTextColor($r2, $g2, $b2); $pdf->SetXY($tx, $y + 0.04); $pdf->Cell(3.5, 0.16, st_kit_pdf_text(preg_replace('#^https?://(www\.)?#i', '', rtrim($s['website'], '/')))); }
  $pdf->SetFillColor($r2, $g2, $b2); $pdf->Rect(0, 3.995, 9.5, 0.13, 'F');
  $pdf->Output('F', $out);
}

/** Word letterhead: the same header and footer, with an empty page to type the letter on. */
function st_kit_docx(array $s, string $out): void {
  $x = fn($t) => htmlspecialchars($t, ENT_XML1 | ENT_QUOTES, 'UTF-8');
  $c1 = substr($s['c1'], 1); $c2 = substr($s['c2'], 1);
  $run = fn($t, $sz, $col, $b = false, $i = false) => '<w:r><w:rPr><w:rFonts w:ascii="Arial" w:hAnsi="Arial"/>' . ($b ? '<w:b/>' : '') . ($i ? '<w:i/>' : '')
    . '<w:color w:val="' . $col . '"/><w:sz w:val="' . $sz . '"/></w:rPr><w:t xml:space="preserve">' . $x($t) . '</w:t></w:r>';
  $logo = ''; $rels = ''; $media = null;
  if ($s['logo'] !== '' && is_file($s['logo']) && ($sz = @getimagesize($s['logo']))) {
    $ext = $sz[2] === IMAGETYPE_PNG ? 'png' : 'jpeg'; $media = ['word/media/logo.' . $ext, $s['logo']];
    $r = $sz[0] / max(1, $sz[1]); $h = 0.8; $w = min(1.6, $h * $r); $h = $w / $r;
    $cx = (int)round($w * 914400); $cy = (int)round($h * 914400);
    $rels = '<Relationship Id="rLogo" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/logo.' . $ext . '"/>';
    $logo = '<w:p><w:pPr><w:spacing w:after="60"/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="' . $cx . '" cy="' . $cy . '"/><wp:docPr id="1" name="Logo"/>'
      . '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
      . '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="1" name="logo"/><pic:cNvPicPr/></pic:nvPicPr>'
      . '<pic:blipFill><a:blip r:embed="rLogo"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="' . $cx . '" cy="' . $cy . '"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
      . '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>';
  }
  $ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"';
  $who = trim(($s['business'] !== '' ? $s['name'] : '') . ($s['title'] !== '' ? ($s['business'] !== '' && $s['name'] !== '' ? ', ' : '') . $s['title'] : ''));
  $header = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:hdr ' . $ns . '>' . $logo
    . '<w:p><w:pPr><w:spacing w:after="0"/></w:pPr>' . $run($s['business'] ?: $s['name'], 40, $c1, true) . '</w:p>'
    . ($s['slogan'] !== '' ? '<w:p><w:pPr><w:spacing w:after="0"/></w:pPr>' . $run($s['slogan'], 19, '6E6E6E', false, true) . '</w:p><w:p><w:pPr><w:spacing w:after="0"/></w:pPr></w:p>' : '')
    . '<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="12" w:space="6" w:color="' . $c2 . '"/></w:pBdr><w:spacing w:after="240"/></w:pPr>'
    . $run(implode('   ·   ', array_filter(array_merge([$who], st_kit_lines($s)))), 17, '3C3C3C') . '</w:p></w:hdr>';
  $footer = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr ' . $ns . '><w:p><w:pPr><w:pBdr><w:top w:val="single" w:sz="8" w:space="6" w:color="' . $c1 . '"/></w:pBdr><w:jc w:val="center"/></w:pPr>'
    . $run(implode('   ·   ', array_merge([$s['business'] ?: $s['name']], st_kit_lines($s))), 15, '646464') . '</w:p></w:ftr>';
  $doc = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document ' . $ns . '><w:body>'
    . '<w:p>' . $run('Date', 21, '3C3C3C') . '</w:p><w:p/><w:p>' . $run('Dear ', 21, '3C3C3C') . '</w:p><w:p/><w:p/><w:p>' . $run('Sincerely,', 21, '3C3C3C') . '</w:p><w:p/><w:p>' . $run($s['name'] ?: $s['business'], 21, '3C3C3C') . '</w:p>'
    . '<w:sectPr><w:headerReference w:type="default" r:id="rHdr"/><w:footerReference w:type="default" r:id="rFtr"/><w:pgSz w:w="12240" w:h="15840"/>'
    . '<w:pgMar w:top="2600" w:right="1300" w:bottom="1600" w:left="1300" w:header="560" w:footer="560" w:gutter="0"/></w:sectPr></w:body></w:document>';
  $z = new ZipArchive();
  if ($z->open($out, ZipArchive::CREATE | ZipArchive::OVERWRITE) !== true) throw new RuntimeException('docx');
  $z->addFromString('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    . '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
    . '<Default Extension="png" ContentType="image/png"/><Default Extension="jpeg" ContentType="image/jpeg"/>'
    . '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    . '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>'
    . '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>');
  $z->addFromString('_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    . '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>');
  $z->addFromString('word/_rels/document.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    . '<Relationship Id="rHdr" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>'
    . '<Relationship Id="rFtr" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/></Relationships>');
  $z->addFromString('word/_rels/header1.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' . $rels . '</Relationships>');
  $z->addFromString('word/document.xml', $doc); $z->addFromString('word/header1.xml', $header); $z->addFromString('word/footer1.xml', $footer);
  if ($media) $z->addFile($media[1], $media[0]);
  $z->close();
}

/** Picture of the letterhead top for Your creations (the PDF itself is the print file). */
function st_kit_preview(array $s, string $out): void {
  $W = 850; $H = 560; $im = imagecreatetruecolor($W, $H);
  $col = fn($hex) => imagecolorallocate($im, ...st_kit_rgb($hex));
  imagefill($im, 0, 0, imagecolorallocate($im, 255, 255, 255));
  imagefilledrectangle($im, 0, 0, $W, 22, $col($s['c1'])); imagefilledrectangle($im, 0, 22, $W, 27, $col($s['c2']));
  $tx = 90;
  if ($s['logo'] !== '' && is_file($s['logo']) && ($src = @imagecreatefromstring((string)file_get_contents($s['logo'])))) {
    $r = imagesx($src) / max(1, imagesy($src)); $w = 150; $h = (int)($w / $r); if ($h > 95) { $h = 95; $w = (int)($h * $r); }
    imagecopyresampled($im, $src, 90, 60 + intdiv(95 - $h, 2), 0, 0, $w, $h, imagesx($src), imagesy($src)); $tx = 90 + $w + 25;
  }
  $bold = st_font('LiberationSans-Bold'); $reg = st_font('LiberationSans-Regular');
  imagettftext($im, 24, 0, $tx, 100, $col($s['c1']), $bold, $s['business'] ?: $s['name']);
  if ($s['slogan'] !== '') imagettftext($im, 12, 0, $tx, 128, imagecolorallocate($im, 110, 110, 110), $reg, $s['slogan']);
  $y = 78; $grey = imagecolorallocate($im, 60, 60, 60);
  foreach (array_merge($s['business'] !== '' && $s['name'] !== '' ? [$s['name']] : [], $s['title'] !== '' ? [$s['title']] : [], array_slice(st_kit_lines($s), 0, 3)) as $i => $l) {
    $b = imagettfbbox(10.5, 0, $i === 0 ? $bold : $reg, $l); imagettftext($im, 10.5, 0, 760 - ($b[2] - $b[0]), $y, $grey, $i === 0 ? $bold : $reg, $l); $y += 19;
  }
  imagesetthickness($im, 2); imageline($im, 90, 178, 760, 178, $col($s['c2']));
  $line = imagecolorallocate($im, 232, 232, 232);
  for ($ly = 218; $ly < $H - 20; $ly += 28) imageline($im, 90, $ly, $ly < 280 ? 420 : 760, $ly, $line);
  imagejpeg($im, $out, 88);
}

/** (Re)build the letterhead, Word file, envelope and preview. Returns the job with new 'files' and 'file'. */
function st_kit_build(array $j): array {
  $s = $j['kit']; $old = array_merge([(string)($j['file'] ?? '')], array_map(fn($f) => basename(parse_url($f[1], PHP_URL_PATH) ?: ''), $j['files'] ?? []));
  $tag = st_id(9); $pub = st_pub_dir();
  $slug = trim(preg_replace('/[^a-z0-9]+/', '-', strtolower($s['business'] ?: $s['name'])), '-') ?: 'business';
  $names = ['lh' => "$tag-$slug-letterhead.pdf", 'doc' => "$tag-$slug-letterhead.docx", 'env' => "$tag-$slug-envelope.pdf", 'pre' => "$tag-letterhead.jpg"];
  st_kit_letterhead_pdf($s, "$pub/{$names['lh']}");
  st_kit_docx($s, "$pub/{$names['doc']}");
  st_kit_envelope_pdf($s, "$pub/{$names['env']}");
  st_kit_preview($s, "$pub/{$names['pre']}");
  foreach ($old as $f) if ($f !== '' && strpos($f, '/') === false && is_file("$pub/$f") && !in_array($f, $names, true)) @unlink("$pub/$f");
  $j['file'] = $names['pre'];
  $j['files'] = [['Letterhead (print PDF)', 'm/' . $names['lh']], ['Letterhead (Word, type your letters)', 'm/' . $names['doc']], ['#10 envelope (print PDF)', 'm/' . $names['env']]];
  return $j;
}

/* ---------- the digital card: a paid job for App Planet's Card Designer agent ---------- */
function st_kit_portal_dir(): string { return rtrim(getenv('STUDIO_PORTAL') ?: ST_KIT_PORTAL_DEFAULT, '/'); }
function st_kit_inputs(array $s): array {
  $in = ['Package' => 'Spark Studios business suite: digital card + letterhead + envelope (10,000 credits, paid)', 'Name' => $s['name'],
    'Title on card' => $s['title'], 'Business' => $s['business'], 'Phone (on card)' => $s['phone'], 'Email (on card + proof)' => $s['email'],
    'Website for the card' => $s['website'], 'Address' => $s['address'], 'Slogan' => $s['slogan'],
    'Brand colors' => $s['c1'] . ' (main), ' . $s['c2'] . ' (accent). The letterhead and envelope already use these: match them.',
    'Social media (one button each on the card)' => implode('; ', array_filter(array_map(fn($k, $l) => ($s[$k] ?? '') !== '' ? "$l: " . $s[$k] : '', array_keys(ST_KIT_SOCIAL), ST_KIT_SOCIAL))),
    'Notes (slogan, button, colors, deadline)' => $s['notes']];
  return array_filter($in, fn($v) => $v !== '');
}
/** Creates the card's design job (paid, queued for the agent). Returns the design job id, or '' if the portal isn't reachable. */
function st_kit_card_job(array $j, array $u): string {
  $p = st_kit_portal_dir() . '/design-jobs.php';
  if (!is_file($p)) { st_log('kit: portal not found', ['job' => $j['id']]); return ''; }
  try {
    require_once $p;
    $s = $j['kit'];
    $dir = dirname(st_kit_portal_dir(), 3) . '/design-uploads/' . date('Ymd-His') . '-spark-' . substr(bin2hex(random_bytes(3)), 0, 6);
    $up = [];
    foreach (['logo' => 'logo', 'photo' => 'headshot'] as $k => $n) if ($s[$k] !== '' && is_file($s[$k])) {
      if (!is_dir($dir)) @mkdir($dir, 0750, true);
      $d = "$dir/0" . (count($up) + 1) . "-$n." . pathinfo($s[$k], PATHINFO_EXTENSION); if (@copy($s[$k], $d)) $up[] = $d;
    }
    $email = norm_email($u['email'] ?? '');
    $client = $email !== '' ? ensure_client($email, $s['name'], $s['business']) : '';
    $ref = 'SPK-' . $j['id'];
    if ($client !== '') store_update('data', function (&$d) use ($client, $ref, $s) {
      $d['clients'][$client]['orders'][] = ['id' => $ref, 'date' => date('c'), 'type' => 'card', 'status' => 'In progress', 'no_showcase' => $s['no_showcase'],
        'label' => 'Digital business card (Spark Studios business suite)'];
      if ($s['no_showcase']) $d['clients'][$client]['no_showcase'] = true;
    });
    return dj_create(['service' => 'card', 'ref' => $ref, 'title' => $s['business'] ?: $s['name'], 'client' => $client, 'email' => $email, 'partner' => '',
      'no_showcase' => $s['no_showcase'], 'inputs' => st_kit_inputs($s), 'uploads' => $up, 'paid' => true]);
  } catch (Throwable $e) {
    st_log('kit: card job failed', ['job' => $j['id'], 'err' => $e->getMessage()]);
    return '';
  }
}
/** The customer's App Planet USA account (made with the card order): sign-in page and their own link to order more cards. */
function st_kit_account(array $u): array {
  $out = ['portal' => 'https://appplanetusa.com/portal/', 'team' => '', 'price' => 50];
  try {
    if (!is_file(st_kit_portal_dir() . '/design-jobs.php')) return $out;
    require_once st_kit_portal_dir() . '/design-jobs.php';
    $out['portal'] = PORTAL_URL; $out['price'] = TEAM_PRICE;
    $d = store_read('data'); $id = client_by_email($d, norm_email($u['email'] ?? ''));
    if ($id !== null && !empty($d['clients'][$id]['key'])) $out['team'] = team_link($d['clients'][$id]);
  } catch (Throwable $e) { st_log('kit: account lookup failed', ['err' => $e->getMessage()]); }
  return $out;
}
/** Email the files (first order, or after a change round). The finished card's link is emailed when it is approved. */
function st_kit_email(array $j, array $u, array $acct, bool $changed = false): void {
  if (empty($u['email'])) return;
  $who = $j['kit']['business'] ?: $j['kit']['name'];
  $files = implode("\n", array_map(fn($f) => '- ' . $f[0] . ': ' . ST_SITE . '/' . $f[1], $j['files'] ?? []));
  $txt = ($changed ? "Your changes are in. Here are your updated files for $who:\n\n" : "Thank you for your order! Here are your files for $who:\n\n") . $files . "\n\n"
    . ($changed ? "Your note went to our card designer, and we'll email you when your updated digital card is ready.\n"
      : "Your digital business card is being designed now. It usually takes 1 to 2 days. We'll email you your completed card and its link as soon as it's ready.\n")
    . "\nYour App Planet USA account: " . $acct['portal'] . "\nSign in with this email address (we send you a code, no password). That's where your card lives, "
    . "and where you can order more cards in the same design for your team for \$" . $acct['price'] . ' each' . ($acct['team'] !== '' ? ":\n" . $acct['team'] : '.') . "\n"
    . "\nYou also have " . max(0, ST_KIT_CHANGES - (int)($j['changes'] ?? 0)) . " free change round(s) left under Your creations: " . ST_SITE . "/#create\n\n" . ST_BRAND;
  st_mail($u['email'], ($changed ? 'Your updated business files: ' : 'Your business suite: ') . $who, $txt);
}
/** Where the card is, in plain words, for Your creations. */
function st_kit_card_status(array $j): array {
  $id = (string)($j['dj'] ?? '');
  $st = '';
  if ($id !== '' && is_file(st_kit_portal_dir() . '/design-jobs.php')) {
    try { require_once st_kit_portal_dir() . '/design-jobs.php'; $st = (string)(dj_get($id)['status'] ?? ''); } catch (Throwable $e) { $st = ''; }
  }
  return match ($st) {
    'approved', 'delivered' => ['ready', 'Your digital card is approved. We email you its link (it also shows in your App Planet USA portal).'],
    'review', 'sent_back', 'manual', 'needs_person' => ['check', 'Your card is designed and our team is checking it. Usually within a day.'],
    'canceled' => ['stop', 'Your card order was stopped. Please use Contact us.'],
    default => ['make', 'Our card designer is creating your digital card. It usually takes 1 to 2 days; we email you when it is ready.'],
  };
}
/** A change round: new details and/or a note. Rebuilds the print files and sends the note to the card job. */
function st_kit_change(array $j, array $in): array {
  $note = mb_substr(trim(str_replace("\r", '', (string)($in['note'] ?? ''))), 0, 1500);
  [$s, $err] = st_kit_sheet($in, $j['kit']);
  if ($err !== '') return [$j, $err];
  foreach (['logo', 'photo'] as $k) { $f = st_kit_upload($k, $j['id']); if ($f !== '' && $f[0] === '!') return [$j, substr($f, 1)]; if ($f !== '') $s[$k] = $f; }
  $changed = array_keys(array_filter(ST_KIT_FIELDS + ['c1' => 0, 'c2' => 0, 'logo' => 0, 'photo' => 0], fn($v, $k) => ($s[$k] ?? '') !== ($j['kit'][$k] ?? ''), ARRAY_FILTER_USE_BOTH));
  if (!$changed && $note === '') return [$j, 'Change a detail or say what to change.'];
  $j['kit'] = $s; $j = st_kit_build($j); $j['changes'] = (int)($j['changes'] ?? 0) + 1;
  $msg = 'Customer change round ' . $j['changes'] . ' of ' . ST_KIT_CHANGES . ($note !== '' ? ': ' . $note : '') . ($changed ? ' | Updated: ' . implode(', ', $changed) . ' (see the order details)' : '');
  if (($id = (string)($j['dj'] ?? '')) !== '') {
    try {
      require_once st_kit_portal_dir() . '/design-jobs.php';
      dj_update($id, function (&$dj) use ($s, $msg) {
        $dj['inputs'] = st_kit_inputs($s); $dj['notes'][] = ['at' => date('c'), 'note' => $msg, 'v' => count($dj['drafts'])];
        if ($dj['status'] === 'review') $dj['status'] = 'sent_back';   // the agent revises it with the note
        dj_log($dj, 'customer change from Spark Studios');
        return '';
      });
    } catch (Throwable $e) { st_log('kit: change not sent', ['job' => $j['id'], 'err' => $e->getMessage()]); }
  }
  return [$j, ''];
}
