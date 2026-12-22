<?php
/* Spark Studios Book author: the novel (2026-12-21).
 * After the person approves the outline, every chapter is drafted at once from the whole outline, then edited in order (see the
 * writing-quality note below). Then:
 *   interior.pdf   real text (FPDF, Liberation Serif embedded), mirrored margins for KDP, running heads, page numbers;
 *   book.epub      EPUB 3 for Kindle;
 *   manuscript.txt the whole story as plain text.
 * KDP margins: kdp.amazon.com/help/topic/G201834190 (no bleed; a 0.75" gutter covers books up to 700 pages). */
declare(strict_types=1);

/* Writing quality (reader feedback on The Lighthouse Key, 2026-12-21: "stiff and repetitive, over-explaining, rule-of-three
 * lists, forced metaphors, pacing doesn't flow, too much telling, clunky dialogue"). Three changes:
 *   1. a stronger writing model (ST_NOVEL_MODEL, reasoning on);
 *   2. a craft brief every chapter is written to (ST_NOVEL_CRAFT);
 *   3. an editor pass: once a chapter's draft is in, an editor revises it against the same faults, in order, seeing the end of
 *      the chapter before it so the voice and pacing carry over. Drafts are written side by side; edits go one after another. */
const ST_NOVEL_MODEL = 'anthropic/claude-opus-5.5';
const ST_NOVEL_CRAFT = <<<'TXT'
How to write it:
- Dramatize, don't summarize. Put the reader inside each scene as it happens: a place, a time, people doing things. Enter scenes late and leave early. Summary only to skip time, in a sentence or two.
- Show feelings through what people do, notice, say and leave unsaid. Never name an emotion the scene already shows, and never explain what a moment means. Trust the reader; do not restate a point or recap what the reader already knows.
- Stay close to one viewpoint character per scene (close third person, past tense). Only write what that character could notice or think, in words they would use.
- Dialogue: real people interrupt, dodge, answer the wrong question, and leave things out. Let the important thing sit under the words. Keep lines short. Use contractions. Use "said" or no tag at all, or a small action beat. No speeches that explain backstory or plot to someone who already knows it.
- Sentences: vary the length; mostly plain, concrete words. Let a short sentence land on its own, but do not fall into a choppy run of short sentences or fragments: let some sentences run long and flow, carrying the reader through a moment. Do not stack descriptions in threes (no "X, Y, and Z" lists of adjectives, images or clauses); one exact detail beats three general ones.
- Figurative language: rarely, and only when it comes from the viewpoint character's own world. Never two in a row. When a plain sentence works, use it.
- Pacing: give quiet moments room and keep tense moments quick. Not every paragraph needs a hook. End the chapter on a turn or a question, never on a summary, a moral or a character reflecting on what it all means.
- Avoid these worn phrases and their cousins: a testament to; tapestry; symphony; dance (as a metaphor); the weight of; palpable; electric; couldn't help but; a sense of; something shifted; a breath she didn't know she was holding; the silence was deafening; in that moment; little did she know; it was as if; every fiber; a whisper of; a mix of X and Y; eyes widened; heart pounded; jaw clenched; a flicker of; a wave of; the air was thick with; somewhere deep inside; for the first time in a long time. Use dashes sparingly (a few per chapter at most).
TXT;

/** The request that drafts one chapter. */
function st_novel_chapter_input(array $j, int $n): array {
  $b = $j['book']; $plan = $j['plan']; $ch = $plan['story'];
  $words = ST_BOOK_KINDS['novel']['words'];
  $outline = '';
  foreach ($ch as $i => $c) $outline .= 'Chapter ' . ($i + 1) . ': ' . $c['title'] . ' - ' . $c['text'] . "\n";
  $ask = "You are writing one chapter of a novel.\n\nTitle: {$b['title']}\nGenre: " . ($b['genre'] ?: 'as the outline suggests')
    . "\nReaders: " . ST_NOVEL_READERS[$b['audience']] . "\nWhat it is about: {$b['about']}\n\n"
    . "Characters:\n" . ($plan['cast'] ?? '') . "\n\nSetting:\n" . ($plan['setting'] ?? '') . "\n\nThe whole outline:\n$outline\n"
    . 'Now write Chapter ' . ($n + 1) . ' ("' . $ch[$n]['title'] . '") in full, about ' . $words . " words.\n"
    . 'What happens in it: ' . $ch[$n]['text'] . "\n"
    . ($n > 0 ? 'It follows straight on from Chapter ' . $n . ': ' . $ch[$n - 1]['text'] . "\n" : "It is the opening chapter: start inside a scene, with a character doing something, and make the reader curious without explaining the premise.\n")
    . ($n < count($ch) - 1 ? 'Do not tell what happens in later chapters; end so the reader wants to turn the page.' . "\n" : "It is the last chapter: bring the story to a satisfying ending.\n")
    . "Keep every name and fact the same as in the outline. Readers of this age should find it natural.\n\n" . ST_NOVEL_CRAFT . "\n\n"
    . "Reply with the chapter's text only: no chapter number or title, no notes, no markdown. Separate paragraphs with a blank line. Mark a scene break with a line that is only * * *";
  return ['model' => ST_NOVEL_MODEL, 'reasoning' => true, 'prompt' => $ask,
    'system_prompt' => 'You are a published novelist known for clean, specific, unshowy prose, natural dialogue and scenes that move. You never pad, never explain the obvious, and never sound like a machine.',
    'max_tokens' => 12000];
}
/** The request that edits one drafted chapter. $prevEnd: the last part of the chapter before it, as finally edited. */
function st_novel_edit_input(array $j, int $n, string $draft, string $prevEnd): array {
  $b = $j['book']; $ch = $j['plan']['story'];
  $ask = "You are the line editor of a novel" . ($b['genre'] ? " ({$b['genre']})" : '') . " for " . ST_NOVEL_READERS[$b['audience']] . ". Below is the draft of Chapter " . ($n + 1)
    . ' ("' . $ch[$n]['title'] . '"). What happens in it: ' . $ch[$n]['text'] . "\n\nCharacters:\n" . ($j['plan']['cast'] ?? '') . "\n\n"
    . ($prevEnd !== '' ? "This is how the chapter before it ends (already final; do not repeat it, just make this chapter pick up naturally from it):\n<<<\n$prevEnd\n>>>\n\n" : '')
    . "Revise the draft so it reads like a strong human-written published novel. Go through it line by line and fix:\n"
    . "- over-explaining: cut sentences that tell the reader what a moment means or repeat what was just shown;\n"
    . "- telling instead of showing: replace named emotions and summaries with action, detail and dialogue;\n"
    . "- lists of three and stacked descriptions: break them up, keep the single best detail;\n"
    . "- forced or stacked metaphors and similes: cut them or make them plain;\n"
    . "- stiff or on-the-nose dialogue: make it natural, shorter, with subtext; people should not explain things they both know;\n"
    . "- repetitive sentence shapes and openings: vary rhythm and length;\n"
    . "- pacing: trim slack, let key beats breathe, and end the chapter on a turn, not a reflection;\n"
    . "- any of the worn phrases listed below.\n"
    . "Keep the same events, order, names, facts and viewpoint, and keep it about the same length (cut what's weak, but write new lines where a scene needs them). Do not add a chapter heading.\n\n"
    . ST_NOVEL_CRAFT . "\n\nThe draft:\n<<<\n$draft\n>>>\n\n"
    . "Reply with the full revised chapter only: no notes, no markdown. Separate paragraphs with a blank line. Mark a scene break with a line that is only * * *";
  return ['model' => ST_NOVEL_MODEL, 'reasoning' => true, 'prompt' => $ask,
    'system_prompt' => 'You are an exacting fiction editor. You make prose specific, natural and alive, and you cut anything that sounds generated.',
    'max_tokens' => 12000];
}
/** The last ~500 words of a finished chapter, for the next chapter's editor. */
function st_novel_tail(string $dir, int $n): string {
  if ($n < 0 || !is_file("$dir/ch$n.txt")) return '';
  $w = preg_split('/\s+/', trim((string)file_get_contents("$dir/ch$n.txt")));
  return implode(' ', array_slice($w, -500));
}
/** Tidies a chapter as the AI wrote it: no headings or markdown, one blank line between paragraphs. */
function st_novel_clean(string $t): string {
  $t = str_replace(["\r\n", "\r"], "\n", trim($t));
  $t = preg_replace('/^\s*(#+\s*)?(chapter\s+[\w-]+)[^\n]{0,80}\n/i', '', $t);   // a chapter heading the AI added
  $t = preg_replace('/\*\*([^*]+)\*\*|__([^_]+)__/', '$1$2', $t);
  $t = preg_replace('/^\s*(\*\s*\*\s*\*|#{1,3}|---+)\s*$/m', "\n* * *\n", $t);
  $t = preg_replace('/ +\* \* \* +/', "\n\n* * *\n\n", $t);                         // a scene break written inside a paragraph
  if (substr_count($t, "\n\n") < 5) $t = str_replace("\n", "\n\n", $t);               // paragraphs on single lines
  $paras = array_values(array_filter(array_map('trim', preg_split('/\n\s*\n/', $t)), fn($p) => $p !== ''));
  $paras = array_map(fn($p) => preg_replace('/\s*\n\s*/', ' ', $p), $paras);
  while ($paras && end($paras) === '* * *') array_pop($paras);
  return implode("\n\n", $paras);
}
/** A paragraph without the *italic* marks (the printed book sets them in plain type). */
function st_novel_plain(string $p): string { return preg_replace('/(?<![\w*])\*(?!\s)([^*\n]+?)(?<!\s)\*(?![\w*])/u', '$1', $p); }
/** A paragraph for the eBook: escaped, with *italic* as <em>. */
function st_novel_html(string $p): string {
  return preg_replace('/(?<![\w*])\*(?!\s)([^*\n]+?)(?<!\s)\*(?![\w*])/u', '<em>$1</em>', htmlspecialchars($p, ENT_XML1 | ENT_QUOTES, 'UTF-8'));
}
/** The chapters as [title, [paragraphs]]. */
function st_novel_chapters(array $j, string $dir): array {
  $out = [];
  foreach ($j['plan']['story'] as $i => $c) {
    $t = st_novel_clean((string)@file_get_contents("$dir/ch$i.txt"));
    $out[] = [$c['title'], array_values(array_filter(explode("\n\n", $t), fn($p) => trim($p) !== ''))];
  }
  return $out;
}

/** Text for FPDF's built-in encoding (Windows-1252): curly quotes and dashes are kept. */
function st_w1252(string $s): string {
  $s = str_replace(["\u{2028}", "\u{00A0}"], ' ', $s);
  $o = @iconv('UTF-8', 'windows-1252//TRANSLIT//IGNORE', $s);
  return $o === false ? preg_replace('/[^\x20-\x7E]/', '?', $s) : $o;
}
function st_fpdf_load(): void {
  if (class_exists('FPDF', false)) return;
  $f = getenv('STUDIO_FPDF') ?: ST_FPDF_DEFAULT;
  if (!is_file($f)) throw new RuntimeException('FPDF not found');
  require_once $f;
}

/** The printed inside pages. Returns the number of pages (even). */
function st_novel_interior(array $j, string $dir): int {
  st_fpdf_load();
  $b = $j['book'];
  [$tw, $th] = ST_TRIMS[$b['trim']];
  $pdf = st_novel_pdf($tw, $th, st_w1252($b['title']), st_w1252($b['author']));
  $chapters = st_novel_chapters($j, $dir);
  // Title page (right), copyright page (left)
  $pdf->blankPage();
  $pdf->SetFont('Serif', 'B', 26);
  $pdf->SetY($th * 72 * 0.28);
  $pdf->MultiCell(0, 32, st_w1252($b['title']), 0, 'C');
  $pdf->Ln(18);
  $pdf->SetFont('Serif', 'I', 15);
  $pdf->MultiCell(0, 20, st_w1252($b['author']), 0, 'C');
  $pdf->blankPage();
  $pdf->SetFont('Serif', '', 9);
  $pdf->SetY($th * 72 - 72 * 2.2);
  $pdf->MultiCell(0, 12, st_w1252('Copyright © ' . date('Y') . ' ' . $b['author'] . ". All rights reserved.\n\n"
    . "No part of this book may be reproduced in any form without written permission from the author, except for brief quotations in a review.\n\n"
    . 'This is a work of fiction. Names, characters, places and events are the product of the author\'s imagination; any resemblance to real people or events is coincidental.'), 0, 'C');
  // Contents (right)
  $pdf->blankPage(true);
  $pdf->SetFont('Serif', 'B', 16);
  $pdf->SetY(72 * 1.4);
  $pdf->Cell(0, 24, 'Contents', 0, 1, 'C');
  $pdf->Ln(10);
  $pdf->SetFont('Serif', '', 11);
  foreach ($chapters as $i => [$title]) $pdf->Cell(0, 17, st_w1252(($i + 1) . '.  ' . $title), 0, 1, 'L');
  // Chapters: each starts on a new right-hand page
  foreach ($chapters as $i => [$title, $paras]) {
    $pdf->blankPage(true);
    if ($i === 0) $pdf->number = 1;   // the story's first page is page 1
    $pdf->opening = true; $pdf->heads = true;
    $pdf->SetY($th * 72 * 0.22);
    $pdf->SetFont('Serif', '', 11);
    $pdf->Cell(0, 16, 'CHAPTER ' . ($i + 1), 0, 1, 'C');
    $pdf->Ln(4);
    $pdf->SetFont('Serif', 'B', 18);
    $pdf->MultiCell(0, 24, st_w1252($title), 0, 'C');
    $pdf->Ln(22);
    $pdf->SetFont('Serif', '', 11);
    $first = true;
    foreach ($paras as $p) {
      if (trim($p) === '* * *') { $pdf->Ln(6); $pdf->line1('*   *   *', 'C'); $pdf->Ln(6); $first = true; continue; }
      $pdf->para(st_w1252(st_novel_plain($p)), !$first);
      $first = false;
    }
  }
  while ($pdf->PageNo() % 2) { $pdf->blankPage(); $pdf->blank = true; }
  $pdf->Output('F', "$dir/interior.pdf");
  return $pdf->PageNo();
}
/** An FPDF page set up for the novel: mirrored margins, running heads and page numbers. */
function st_novel_pdf(float $tw, float $th, string $title, string $author): object {
  $pdf = new class('P', 'pt', [$tw * 72, $th * 72]) extends FPDF {
    public string $bt = ''; public string $ba = ''; public bool $heads = false; public bool $opening = false; public bool $blank = false; public int $number = 0;
    public float $lh = 15.0; public float $gut = 54; public float $out = 43.2; public float $top = 54; public float $bot = 54;
    function margins(): void {
      $odd = $this->PageNo() % 2 === 1;   // right-hand page: the gutter (spine side) is on the left
      $this->SetLeftMargin($odd ? $this->gut : $this->out); $this->SetRightMargin($odd ? $this->out : $this->gut);
      $this->SetX($this->lMargin);
    }
    function Header(): void {
      $this->margins();
      if ($this->heads && !$this->opening && $this->PageNo() > 1) {
        $this->SetFont('Serif', 'I', 9);
        $this->SetY($this->top - 26);
        $this->Cell(0, 12, $this->PageNo() % 2 ? $this->bt : $this->ba, 0, 0, 'C');
        $this->SetFont('Serif', '', 11);
      }
      $this->SetY($this->top);
    }
    function Footer(): void {
      if ($this->heads && $this->number > 0 && !$this->blank) {
        $f = [$this->FontFamily, $this->FontStyle, $this->FontSizePt];
        $this->SetFont('Serif', '', 9);
        $this->SetY($this->h - $this->bot + 14);
        $this->Cell(0, 12, (string)$this->number, 0, 0, 'C');
        $this->SetFont(...$f);
      }
      if ($this->number > 0) $this->number++;
      $this->opening = false; $this->blank = false;
    }
    /** A new page with nothing on it yet; $right: make sure it is a right-hand page. */
    function blankPage(bool $right = false): void {
      $this->AddPage();
      if ($right && $this->PageNo() % 2 === 0) { $h = $this->heads; $this->heads = false; $this->AddPage(); $this->blank = true; $this->heads = $h; }
    }
    private function room(): void {
      if ($this->y + $this->lh > $this->h - $this->bot) { $this->AddPage(); $this->SetFont('Serif', '', 11); }
    }
    /** One line of text; 'J' spreads the words to fill the line. */
    function line1(string $s, string $align = 'L', float $indent = 0): void {
      $this->room();
      $w = $this->w - $this->lMargin - $this->rMargin - $indent;
      $this->SetX($this->lMargin + $indent);
      if ($align === 'J') {
        $ns = substr_count($s, ' ');
        $this->ws = $ns > 0 ? ($w - $this->GetStringWidth($s)) / $ns : 0;
        $this->_out(sprintf('%.3F Tw', $this->ws * $this->k));
        $this->Cell($w, $this->lh, $s, 0, 2, 'L');
        $this->ws = 0; $this->_out('0 Tw');
      } else $this->Cell($w, $this->lh, $s, 0, 2, $align);
    }
    /** A paragraph, justified, with a first-line indent (not after a heading or a scene break). */
    function para(string $s, bool $indent): void {
      $words = preg_split('/ +/', trim($s));
      $lines = []; $line = ''; $first = true;
      foreach ($words as $wd) {
        $max = $this->w - $this->lMargin - $this->rMargin - ($first && $indent ? 18 : 0);
        $try = $line === '' ? $wd : "$line $wd";
        if ($line !== '' && $this->GetStringWidth($try) > $max) { $lines[] = [$line, $first]; $line = $wd; $first = false; }
        else $line = $try;
      }
      if ($line !== '') $lines[] = [$line, $first];
      foreach ($lines as $k => [$l, $f]) $this->line1($l, $k === count($lines) - 1 ? 'L' : 'J', $f && $indent ? 18 : 0);
    }
  };
  $pdf->bt = $title; $pdf->ba = $author;
  $pdf->SetAutoPageBreak(false);
  $pdf->SetMargins(54, 54, 43.2);
  $pdf->SetCreator('Spark Studios'); $pdf->SetTitle($title); $pdf->SetAuthor($author);
  $fd = __DIR__ . '/fonts/pdf';
  $pdf->AddFont('Serif', '', 'LiberationSerif-Regular.json', $fd);
  $pdf->AddFont('Serif', 'I', 'LiberationSerif-Italic.json', $fd);
  $pdf->AddFont('Serif', 'B', 'LiberationSerif-Bold.json', $fd);
  $pdf->SetFont('Serif', '', 11);
  return $pdf;
}

/** The Kindle eBook (EPUB 3, with an NCX for older readers). */
function st_novel_epub(array $j, string $dir): void {
  $b = $j['book'];
  $x = fn(string $s) => htmlspecialchars($s, ENT_XML1 | ENT_QUOTES, 'UTF-8');
  $uid = 'urn:uuid:' . vsprintf('%s%s-%s-%s-%s-%s%s%s', str_split(bin2hex(random_bytes(16)), 4));
  $chapters = st_novel_chapters($j, $dir);
  $page = fn(string $title, string $body) => "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<!DOCTYPE html>\n"
    . "<html xmlns=\"http://www.w3.org/1999/xhtml\" xmlns:epub=\"http://www.idpf.org/2007/ops\" lang=\"en\" xml:lang=\"en\">\n"
    . "<head><meta charset=\"UTF-8\"/><title>" . $x($title) . "</title><link rel=\"stylesheet\" type=\"text/css\" href=\"style.css\"/></head>\n<body>\n$body\n</body>\n</html>\n";
  $z = new ZipArchive();
  @unlink("$dir/book.epub");
  $z->open("$dir/book.epub", ZipArchive::CREATE);
  $z->addFromString('mimetype', 'application/epub+zip');
  $z->setCompressionName('mimetype', ZipArchive::CM_STORE);
  $z->addFromString('META-INF/container.xml', '<?xml version="1.0" encoding="UTF-8"?>' . "\n"
    . '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>');
  $z->addFromString('OEBPS/style.css', "body{font-family:serif;line-height:1.45;margin:0 4%}\np{margin:0;text-indent:1.5em;text-align:justify}\np.first,p.brk+p{text-indent:0}\n"
    . "p.brk{text-align:center;text-indent:0;margin:1em 0}\nh1{text-align:center;font-size:1.5em;margin:2em 0 1.5em}\nh1 span{display:block;font-size:.6em;font-weight:normal;letter-spacing:.1em;margin-bottom:.5em}\n"
    . ".title{text-align:center;margin-top:30%}\n.title h1{font-size:2em}\n.small{text-align:center;font-size:.8em;margin-top:2em}\nimg.cover{width:100%}\n");
  $z->addFile("$dir/ebook-cover.jpg", 'OEBPS/cover.jpg');
  $z->addFromString('OEBPS/cover.xhtml', $page('Cover', '<div><img class="cover" src="cover.jpg" alt="' . $x($b['title']) . '"/></div>'));
  $z->addFromString('OEBPS/title.xhtml', $page($b['title'], '<div class="title"><h1>' . $x($b['title']) . '</h1><p class="first" style="text-align:center">' . $x($b['author']) . '</p></div>'
    . '<p class="small">Copyright © ' . date('Y') . ' ' . $x($b['author']) . '. All rights reserved.</p>'));
  $nav = ''; $ncx = ''; $man = ''; $spine = '';
  foreach ($chapters as $i => [$title, $paras]) {
    $n = $i + 1;
    $body = "<h1><span>Chapter $n</span>" . $x($title) . "</h1>\n";
    $first = true;
    foreach ($paras as $p) {
      if (trim($p) === '* * *') { $body .= "<p class=\"brk\">* * *</p>\n"; continue; }
      $body .= '<p' . ($first ? ' class="first"' : '') . '>' . st_novel_html($p) . "</p>\n"; $first = false;
    }
    $z->addFromString("OEBPS/ch$n.xhtml", $page("Chapter $n", $body));
    $nav .= "<li><a href=\"ch$n.xhtml\">Chapter $n: " . $x($title) . "</a></li>\n";
    $ncx .= "<navPoint id=\"n$n\" playOrder=\"$n\"><navLabel><text>Chapter $n: " . $x($title) . "</text></navLabel><content src=\"ch$n.xhtml\"/></navPoint>\n";
    $man .= "<item id=\"ch$n\" href=\"ch$n.xhtml\" media-type=\"application/xhtml+xml\"/>\n";
    $spine .= "<itemref idref=\"ch$n\"/>\n";
  }
  $z->addFromString('OEBPS/nav.xhtml', $page('Contents', "<nav epub:type=\"toc\" id=\"toc\"><h1>Contents</h1><ol>\n$nav</ol></nav>"));
  $z->addFromString('OEBPS/toc.ncx', '<?xml version="1.0" encoding="UTF-8"?>' . "\n<ncx xmlns=\"http://www.daisy.org/z3986/2005/ncx/\" version=\"2005-1\"><head><meta name=\"dtb:uid\" content=\"$uid\"/></head>"
    . '<docTitle><text>' . $x($b['title']) . "</text></docTitle><navMap>\n$ncx</navMap></ncx>");
  $z->addFromString('OEBPS/content.opf', '<?xml version="1.0" encoding="UTF-8"?>' . "\n"
    . "<package xmlns=\"http://www.idpf.org/2007/opf\" version=\"3.0\" unique-identifier=\"bookid\" xml:lang=\"en\">\n"
    . "<metadata xmlns:dc=\"http://purl.org/dc/elements/1.1/\"><dc:identifier id=\"bookid\">$uid</dc:identifier><dc:title>" . $x($b['title']) . '</dc:title>'
    . '<dc:creator>' . $x($b['author']) . '</dc:creator><dc:language>en</dc:language><meta property="dcterms:modified">' . gmdate('Y-m-d\TH:i:s\Z') . "</meta><meta name=\"cover\" content=\"cover-image\"/></metadata>\n"
    . "<manifest>\n<item id=\"nav\" href=\"nav.xhtml\" media-type=\"application/xhtml+xml\" properties=\"nav\"/>\n<item id=\"ncx\" href=\"toc.ncx\" media-type=\"application/x-dtbncx+xml\"/>\n"
    . "<item id=\"css\" href=\"style.css\" media-type=\"text/css\"/>\n<item id=\"cover-image\" href=\"cover.jpg\" media-type=\"image/jpeg\" properties=\"cover-image\"/>\n"
    . "<item id=\"cover\" href=\"cover.xhtml\" media-type=\"application/xhtml+xml\"/>\n<item id=\"title\" href=\"title.xhtml\" media-type=\"application/xhtml+xml\"/>\n$man</manifest>\n"
    . "<spine toc=\"ncx\">\n<itemref idref=\"cover\" linear=\"no\"/>\n<itemref idref=\"title\"/>\n<itemref idref=\"nav\"/>\n$spine</spine>\n</package>\n");
  $z->close();
}
/** The whole story as plain text, for editing. */
function st_novel_manuscript(array $j, string $dir): void {
  $b = $j['book'];
  $t = $b['title'] . "\nby " . $b['author'] . "\n\n";
  foreach (st_novel_chapters($j, $dir) as $i => [$title, $paras]) $t .= "\n\nChapter " . ($i + 1) . ": $title\n\n" . implode("\n\n", array_map('st_novel_plain', $paras)) . "\n";
  file_put_contents("$dir/manuscript.txt", $t);
}
