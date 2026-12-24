window.getSpeakerMsg = function(text) {
    let speaker, msg;
    const b = text.split(': ')
    speaker = 'Narrator'
    msg = b.join(' ')
    let i;
    for (i=0; i < b.length; i++) {
       if (b[i].replaceAll(' ','_') in characterMap) {
          speaker = b[i].replaceAll(' ','_');
         if ( (i+1) < b.length) msg = b.slice(i+1,).join(' ');
         break;
       }
    }
    msg = msg.replaceAll('~','');
    return [speaker, msg.replaceAll('~',' ')]
}

