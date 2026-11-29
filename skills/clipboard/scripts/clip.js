// Put a message on a macOS pasteboard, then read it back to prove it landed.
//
// Called by clip.sh:  osascript -l JavaScript clip.js <pasteboard-name> <text-file> [html-file]
//   pasteboard-name  "" for the real clipboard, or a private name for testing
//   text-file        plain-text version (UTF-8), always written
//   html-file        optional rich version (UTF-8), for Gmail and other rich editors
//
// Files are read as UTF-8 explicitly, so curly quotes, dashes and emoji survive
// no matter what locale the shell runs under.
ObjC.import('AppKit');

function readUtf8(path) {
  const s = $.NSString.stringWithContentsOfFileEncodingError(path, $.NSUTF8StringEncoding, null);
  if (s.isNil()) throw new Error('could not read ' + path + ' as UTF-8');
  return ObjC.unwrap(s);
}

function run(argv) {
  const name = argv[0] || '';
  const textPath = argv[1];
  const htmlPath = argv[2] || '';

  const text = readUtf8(textPath).trim();
  if (!text) throw new Error('the text file is empty, nothing to copy');
  let html = htmlPath ? readUtf8(htmlPath).trim() : '';
  // Apple's HTML readers (textutil, and likely Mail/Notes) decode untagged HTML
  // as Latin-1 and garble dashes, curly quotes and emoji. Tag it as UTF-8.
  if (html && !/<meta[^>]+charset/i.test(html)) html = '<meta charset="utf-8">' + html;

  const pb = name ? $.NSPasteboard.pasteboardWithName(name) : $.NSPasteboard.generalPasteboard;
  pb.clearContents;
  if (html) pb.setStringForType($(html), $.NSPasteboardTypeHTML);
  pb.setStringForType($(text), $.NSPasteboardTypeString);

  const back = pb.stringForType($.NSPasteboardTypeString);
  if (back.isNil() || ObjC.unwrap(back) !== text) {
    throw new Error('read-back from the clipboard did not match what was written');
  }
  if (html) {
    const backHtml = pb.stringForType($.NSPasteboardTypeHTML);
    if (backHtml.isNil()) throw new Error('rich version did not land on the clipboard');
  }

  const lines = text.split('\n').length;
  return 'copied ' + text.length + ' characters, ' + lines + ' line' + (lines === 1 ? '' : 's') +
    (html ? ' (plain + rich text)' : ' (plain text)');
}
