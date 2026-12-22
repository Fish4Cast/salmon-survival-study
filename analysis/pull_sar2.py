import subprocess,re,os,time
B='https://www.cbr.washington.edu'
for esu in ('UC_Ch1','UC_Ch23','UC_Sthd','MC_Sthd','LC_Sthd','MC_Coho','SR_Ch1','SR_Sthd','SR_Ch3','SR_Sock'):
  for proj in ('BON','MCN-M'):
    for rt in ('W','A','H'):
      f=f'sar/{esu}_{proj}_{rt}.csv'
      if os.path.exists(f) and os.path.getsize(f)>200: continue
      h=subprocess.run(['curl','-s','-L','--max-time','300',f'{B}/dart/cs/php/rpt/pit_sar_esu.php?sc=1&esu_type={esu}&proj={proj}&rt={rt}&age=all&grouptype=basin'],capture_output=True,text=True).stdout
      m=re.search(r'href="(/dart/cs/php/lib/file_wrapper\.php\?type=csv&fname=[^"]+?\.csv)"',h)
      if not m: print('nolink',esu,proj,rt,flush=True); continue
      subprocess.run(['curl','-s','--max-time','120','-o',f,B+m.group(1).replace('&amp;','&')])
      print(esu,proj,rt,os.path.getsize(f),flush=True); time.sleep(1)
print('ALL DONE')
