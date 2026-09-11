-- Konversi .docx -> .pdf lewat Microsoft Word (dipakai untuk pratinjau visual saat build).
-- osascript skripsi/tools/docx2pdf.applescript <in.docx> <out.pdf>
on run argv
  set inPath to item 1 of argv
  set outPath to item 2 of argv
  with timeout of 600 seconds
    tell application "Microsoft Word"
      set display alerts to alerts none
      close every document saving no
      open file name inPath add to recent files false
      set n to 0
      repeat until (count of documents) > 0 or n > 60
        delay 1
        set n to n + 1
      end repeat
      set d to document 1
      save as d file name outPath file format format PDF
      close d saving no
      set display alerts to alerts all
    end tell
  end timeout
end run
