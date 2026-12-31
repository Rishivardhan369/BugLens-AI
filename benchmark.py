"""Offline, synthetic duplicate-candidate check. No API calls."""
import buglens as app

# Each pair has an intended same-symptom label. No claim of common root cause.
PAIRS = [
    (True, 'CSV export loses accents', 'CSV export loses accents on Windows'),
    (True, 'Startup freeze', 'App hangs on launch'),
    (True, 'Login times out', 'Timeout while signing in'),
    (True, 'Large upload crashes client', 'Desktop app quits unexpectedly when uploading large files'),
    (True, 'Image download freezes', 'Downloading photos stops responding'),
    (True, 'Search results missing on mobile', 'Mobile search results missing'),
    (True, 'Editor locks up when pasting', 'Pasting text makes editor unresponsive'),
    (True, 'Dark mode resets on restart', 'Dark mode resets on restart in Linux'),
    (True, 'Saving PDF breaks layout', 'Document formatting lost after PDF save'),
    (True, 'Report export crashes', 'Exporting reports closes unexpectedly'),
    (False, 'File upload crashes on Windows', 'File upload freezes on Windows'),
    (False, 'App hangs on download', 'App hangs on upload'),
    (False, 'Login timeout on mobile', 'Login timeout on mobile no longer occurs'),
    (False, 'Cannot open PDF files', 'Cannot print PDF files'),
    (False, 'Missing icons in toolbar', 'Toolbar missing on startup'),
    (False, 'CSV export loses accents', 'CSV export adds blank rows'),
    (False, 'Dark theme renders white text', 'Dark theme renders black text'),
    (False, 'Startup crash on Linux', 'Keyboard shortcuts disappear'),
    (False, 'Avatar upload crashes', 'Invoice upload crashes'),
    (False, 'Image download timeout', 'Image download crashes'),
]

def evaluate():
    scores = {'Title overlap alone (45%)': [], 'Local duplicate rules': []}
    for expected, title, other in PAIRS:
        refs = app.evidence(title, [dict(title=other, url='https://github.com/example/app/issues/2')])
        baseline = refs[0]['score'] >= 45
        suggestion = app.local(title, '', refs)['label'] == 'Possible duplicate'
        for rows, predicted in zip(scores.values(), [baseline, suggestion]):
            rows.append((expected, predicted, title, other))
    return scores

def metrics(rows):
    tp = sum(a and p for a,p,*_ in rows)
    fp = sum(not a and p for a,p,*_ in rows)
    fn = sum(a and not p for a,p,*_ in rows)
    tn = len(rows) - tp - fp - fn
    return tp, fp, fn, tn

if __name__ == '__main__':
    print('Synthetic title pairs only. Search and inference excluded.')
    for name, rows in evaluate().items():
        tp, fp, fn, tn = metrics(rows)
        print(f'\n{name} | correct {tp+tn}/{len(rows)} | TP {tp} FP {fp} FN {fn} TN {tn}')
        print(f'Precision {tp/max(1,tp+fp):.1%} | Recall {tp/max(1,tp+fn):.1%}')
        for expected, predicted, title, other in rows:
            if expected != predicted:
                print('  ', 'Missed' if expected else 'False match', '-', title, '/', other)
