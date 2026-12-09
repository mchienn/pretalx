 155 | def format_map(
 156 |     template, context, raise_on_missing=True, mode=MODE_PLAIN, formatter=SafeFormatter
 157 | ):
 158 |     if isinstance(template, FormattedString):
 159 |         raise SuspiciousOperation(
 160 |             "A FormattedString cannot be formatted a second time."
 161 |         )
 162 |     if not isinstance(template, str):
 163 |         template = str(template)
 164 |     if isinstance(context, SafeFormatter):
 165 |         if formatter is not SafeFormatter:
 166 |             raise TypeError(
 167 |                 "Incorrect formatter. Pass a mapping and a formatter, or a formatter context."
 168 |             )
 169 |         instance = context.for_output(raise_on_missing=raise_on_missing, mode=mode)
 170 |     else:
 171 |         instance = formatter(context, raise_on_missing, mode=mode)
 172 |     return FormattedString(instance.format(template))
