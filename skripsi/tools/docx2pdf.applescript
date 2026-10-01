-- Konversi .docx -> .pdf lewat Microsoft Word (dipakai untuk pratinjau visual saat build).
-- Aman dijalankan walau Word sedang dipakai: dokumen lain TIDAK disentuh. Skrip menyalin input ke
-- berkas sementara bernama unik, membuka salinan itu saja, menyimpannya sebagai PDF, lalu hanya
-- menutup salinan itu.
-- osascript skripsi/tools/docx2pdf.applescript <in.docx> <out.pdf>
on run argv
  set inPath to item 1 of argv
  set outPath to item 2 of argv
  set tmpName to "docx2pdf_" & (do shell script "date +%s%N | cut -c1-16") & ".docx"
  set tmpPath to (do shell script "dirname " & quoted form of outPath) & "/" & tmpName
  do shell script "cp " & quoted form of inPath & " " & quoted form of tmpPath
  with timeout of 600 seconds
    tell application "Microsoft Word"
      set display alerts to alerts none
      open file name tmpPath add to recent files false
      set d to missing value
      set n to 0
      repeat until d is not missing value or n > 60
        try
          set d to document tmpName
        end try
        if d is missing value then
          delay 1
          set n to n + 1
        end if
      end repeat
      save as document tmpName file name outPath file format format PDF
      repeat 15 times
        try
          close document tmpName saving no
          exit repeat
        end try
        delay 1
      end repeat
      set display alerts to alerts all
    end tell
  end timeout
  do shell script "rm -f " & quoted form of tmpPath
end run
