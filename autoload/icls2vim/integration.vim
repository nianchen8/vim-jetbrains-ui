" Optional adapters for third-party plugins.

let s:root = fnamemodify(expand('<sfile>:p'), ':h:h:h')
let s:catalog = v:null
let s:active_profiles = {}
let s:applied_groups = {}
let s:saved_groups = {}
let s:group_refs = {}

function! s:mapping_catalog() abort
  if s:catalog is v:null
    let l:path = s:root . '/src/icls2vim/data/mappings.json'
    try
      let s:catalog = json_decode(join(readfile(l:path), "\n"))
    catch
      throw 'icls2vim: cannot load integration mappings: ' . v:exception
    endtry
  endif
  return s:catalog
endfunction

function! s:external_profiles() abort
  return filter(
        \ copy(get(g:, 'icls2vim_profiles', [])),
        \ 'icls2vim#integration#is_external(v:val)')
endfunction

function! s:owns_current_theme() abort
  let l:theme = get(g:, 'icls2vim_colorscheme', '')
  return !empty(l:theme) && l:theme ==# get(g:, 'colors_name', '')
endfunction

function! s:save_group(group) abort
  if has_key(s:saved_groups, a:group)
    return
  endif
  if exists('*hlget')
    let s:saved_groups[a:group] = hlget(a:group)
  else
    let s:saved_groups[a:group] =
          \ execute('silent highlight ' . a:group)
  endif
endfunction

function! s:restore_group(group) abort
  let l:saved = get(s:saved_groups, a:group, [])
  if exists('*hlset')
    execute 'highlight clear ' . a:group
    if !empty(l:saved)
      call hlset(l:saved)
    endif
  else
    execute l:saved
  endif
endfunction

function! s:retain_group(group) abort
  call s:save_group(a:group)
  let s:group_refs[a:group] = get(s:group_refs, a:group, 0) + 1
endfunction

function! s:release_group(group) abort
  let l:count = get(s:group_refs, a:group, 0) - 1
  if l:count > 0
    let s:group_refs[a:group] = l:count
    return
  endif
  call s:restore_group(a:group)
  unlet! s:group_refs[a:group]
  unlet! s:saved_groups[a:group]
endfunction

function! s:apply_profile(name) abort
  let l:new_profile = !has_key(s:active_profiles, a:name)
  let l:catalog = s:mapping_catalog()
  let l:profile = get(get(l:catalog, 'profiles', {}), a:name, {})
  let l:applied = []
  for [l:group, l:role_name] in items(get(l:profile, 'group_links', {}))
    let l:role = get(get(l:catalog, 'roles', {}), l:role_name, {})
    let l:targets = get(l:role, 'groups', [])
    if empty(l:targets) || !hlexists(l:targets[0])
      continue
    endif
    if l:new_profile
      call s:retain_group(l:group)
    endif
    execute 'highlight! link ' . l:group . ' ' . l:targets[0]
    call add(l:applied, l:group)
  endfor
  if l:new_profile
    let s:active_profiles[a:name] = 1
    let s:applied_groups[a:name] = l:applied
  endif
endfunction

function! icls2vim#integration#detach(name) abort
  if !has_key(s:active_profiles, a:name)
    return
  endif

  for l:group in get(s:applied_groups, a:name, [])
    call s:release_group(l:group)
  endfor
  unlet s:active_profiles[a:name]
  unlet! s:applied_groups[a:name]
endfunction

function! icls2vim#integration#detach_all() abort
  for l:name in keys(s:active_profiles)
    call icls2vim#integration#detach(l:name)
  endfor
endfunction

function! icls2vim#integration#is_external(name) abort
  let l:profiles = get(s:mapping_catalog(), 'profiles', {})
  return get(get(l:profiles, a:name, {}), 'external', 0) == v:true
endfunction

function! icls2vim#integration#sync() abort
  if !s:owns_current_theme()
    call icls2vim#integration#detach_all()
    return
  endif

  let l:desired = s:external_profiles()
  for l:name in keys(s:active_profiles)
    if index(l:desired, l:name) < 0
      call icls2vim#integration#detach(l:name)
    endif
  endfor
  for l:name in l:desired
    call s:apply_profile(l:name)
  endfor
endfunction

function! icls2vim#integration#sync_if_needed() abort
  if !empty(s:active_profiles) || !empty(s:external_profiles())
    call icls2vim#integration#sync()
  endif
endfunction

function! icls2vim#integration#enable(name) abort
  if !icls2vim#integration#is_external(a:name)
    throw 'icls2vim: unknown external integration: ' . a:name
  endif
  let l:profiles = copy(get(g:, 'icls2vim_profiles', []))
  if index(l:profiles, a:name) < 0
    call add(l:profiles, a:name)
  endif
  let g:icls2vim_profiles = l:profiles
  call icls2vim#integration#sync()
endfunction

function! icls2vim#integration#disable(name) abort
  call icls2vim#integration#detach(a:name)
  let g:icls2vim_profiles = filter(
        \ copy(get(g:, 'icls2vim_profiles', [])),
        \ 'v:val !=# a:name')
endfunction

function! icls2vim#integration#status() abort
  return {
        \ 'active': sort(keys(s:active_profiles)),
        \ 'configured': sort(s:external_profiles()),
        \ }
endfunction
