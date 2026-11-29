// Frontend: chỉ nhập dữ liệu và hiển thị; thuật toán chạy ở Python.
const $ = id => document.getElementById(id);
const samples = [
'530070000600195000098000060800060003400803001700020006060000280000419005000080079',
'800000000003600000070090200050007000000045700000100030001000068008500010090000400'
].map(s => Array.from({length:9},(_,r)=>Array.from(s.slice(r*9,r*9+9),Number)));
const descriptions = ['Thử các số hợp lệ theo thứ tự, quay lui nếu gặp mâu thuẫn.','Kết hợp quay lui và lan truyền ràng buộc để thu hẹp miền giá trị.','Bổ sung MRV: ưu tiên ô có ít giá trị còn lại nhất.'];
let original = null, busy = false;
const inputs = Array.from({length:81},(_,i)=>{
  const input=document.createElement('input');
  input.type='text'; input.inputMode='numeric'; input.maxLength=1; input.autocomplete='off';
  input.setAttribute('aria-label',`Hàng ${Math.floor(i/9)+1}, cột ${i%9+1}`);
  input.addEventListener('input',()=>{input.value=input.value.replace(/[^1-9]/g,''); input.classList.toggle('given',!!input.value); clearResults(); count(); status('Đã chỉnh sửa đề bài.');});
  input.addEventListener('keydown',e=>{const offsets={ArrowUp:-9,ArrowDown:9,ArrowLeft:-1,ArrowRight:1}; if(e.key in offsets){e.preventDefault(); inputs[i+offsets[e.key]]?.focus();}});
  $('board').append(input); return input;
});
function readBoard(){return Array.from({length:9},(_,r)=>inputs.slice(r*9,r*9+9).map(x=>Number(x.value)||0));}
function count(){const b=original||readBoard(); $('clues').textContent=`${b.flat().filter(Boolean).length} ô cho trước`;}
function render(board, clues=null){inputs.forEach((input,i)=>{const r=Math.floor(i/9),c=i%9; input.value=board[r][c]||''; input.readOnly=!!clues; input.className=clues?(clues[r][c]?'given':'solved'):(board[r][c]?'given':'');});count();}
function status(message,error=false){$('status').textContent=message;$('status').classList.toggle('error',error);}
function clearResults(){$('results').innerHTML='<tr><td colspan="7">Chưa có kết quả.</td></tr>';$('chart').replaceChildren();}
function load(){original=null;render(samples[Number($('sample').value)]);clearResults();status('Đã nạp đề mẫu. Chọn phương pháp rồi nhấn Giải Sudoku.');}
function setBusy(value){busy=value;document.querySelectorAll('button,select,#board input').forEach(x=>x.disabled=value);}
function showResults(results){const tbody=$('results');tbody.replaceChildren();const chart=$('chart');chart.replaceChildren();const max=Math.max(...results.map(x=>x.elapsed_ms),0.000001);for(const result of results){const row=tbody.insertRow();for(const value of [result.method,result.solution?'Có lời giải':'Vô nghiệm',result.elapsed_ms.toFixed(3),result.nodes,result.attempts,result.backtracks,result.reductions]){row.insertCell().textContent=value;}if(results.length>1){const line=document.createElement('div');line.className='bar-row';const label=document.createElement('span');label.textContent=result.method;const track=document.createElement('div');track.className='track';const bar=document.createElement('div');bar.className='bar';bar.style.width=`${result.elapsed_ms/max*100}%`;track.append(bar);const time=document.createElement('span');time.textContent=`${result.elapsed_ms.toFixed(3)} ms`;line.append(label,track,time);chart.append(line);}}}
async function run(compare){if(busy)return;const board=original||readBoard();clearResults();setBusy(true);status('Đang giải Sudoku…');try{const response=await fetch('/api/solve',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({board,method:$('method').value,compare})});const data=await response.json();if(!response.ok)throw new Error(data.error||'Không thể giải Sudoku.');showResults(data.results);const best=[...data.results].reverse().find(x=>x.solution);if(best){original=board.map(r=>r.slice());render(best.solution,original);status('Đã giải xong. Bạn có thể so sánh lại hoặc khôi phục đề gốc.');}else{original=null;render(board);status('Không tìm thấy lời giải thỏa mãn các ràng buộc.',true);}}catch(e){status(`Lỗi: ${e.message}`,true);}finally{setBusy(false);}}
$('solve').onclick=()=>run(false);$('compare').onclick=()=>run(true);$('load').onclick=load;
$('restore').onclick=()=>{if(original){const b=original;original=null;render(b);clearResults();status('Đã khôi phục đề gốc.');}else status('Bạn đang xem đề gốc.');};
$('clear').onclick=()=>{original=null;render(Array.from({length:9},()=>Array(9).fill(0)));clearResults();status('Đã xóa bảng. Nhập đề Sudoku mới.');};
$('method').onchange=()=>{$('description').textContent=descriptions[$('method').selectedIndex];};$('method').onchange();load();
