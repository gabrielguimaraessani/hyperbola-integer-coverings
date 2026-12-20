% Local numeric bibliography style (English).
ENTRY { author title journal volume year pages note url } {} {}
INTEGERS { i total }
FUNCTION {iniciar}
{ "\begin{thebibliography}{99}" write$ newline$ "\small" write$ newline$ }
FUNCTION {nomes}
{ #1 'i := author num.names$ 'total :=
  { total i < { #0 } { #1 } if$ }
  { i #1 > { i total = { " and " } { ", " } if$ write$ } 'skip$ if$
    author i "{ff~}{vv~}{ll}{, jj}" format.name$ write$
    i #1 + 'i := }
  while$
}
FUNCTION {item}
{ newline$ "\bibitem{" cite$ * "}" * write$ newline$
  nomes ". " write$ "\emph{" title * "}." * write$ newline$
  journal empty$ 'skip$
    { journal " " * volume * " (" * year * ")" * write$
      pages empty$ 'skip$ { ", " pages * write$ } if$ ". " write$ } if$
  note empty$ 'skip$ { note ". " * write$ } if$
  "\url{" url * "}" * write$ newline$
}
FUNCTION {ordenar} { cite$ 'sort.key$ := }
FUNCTION {fechar} { "\end{thebibliography}" write$ newline$ }
FUNCTION {article} { item }
FUNCTION {misc} { item }
READ
ITERATE {ordenar}
SORT
EXECUTE {iniciar}
ITERATE {item}
EXECUTE {fechar}
