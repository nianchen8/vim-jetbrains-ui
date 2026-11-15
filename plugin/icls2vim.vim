if exists('g:loaded_icls2vim')
  finish
endif
let g:loaded_icls2vim = 1

command! -nargs=? -complete=file ICls2Vim
      \ call icls2vim#convert(<q-args>)
