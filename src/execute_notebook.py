"""Execute this pure-Python notebook without a network-bound Jupyter kernel."""
from pathlib import Path
import base64
import contextlib
import io
import os
import traceback
import nbformat


def execute(path):
    path = Path(path).resolve()
    os.chdir(path.parent)
    os.environ['MPLCONFIGDIR'] = str(path.parent / '.runtime/matplotlib')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import IPython.display

    notebook = nbformat.read(path, as_version=4)
    namespace = {'__name__': '__main__'}
    outputs = []

    def display(*objects, **kwargs):
        for obj in objects:
            data = {'text/plain': repr(obj)}
            for method, mime in [('_repr_html_', 'text/html'), ('_repr_markdown_', 'text/markdown')]:
                if hasattr(obj, method):
                    result = getattr(obj, method)()
                    if result is not None:
                        data[mime] = result
            outputs.append(nbformat.v4.new_output('display_data', data=data, metadata={}))

    def show(*args, **kwargs):
        for number in plt.get_fignums():
            figure = plt.figure(number)
            buffer = io.BytesIO()
            figure.savefig(buffer, format='png', dpi=120, bbox_inches='tight')
            outputs.append(nbformat.v4.new_output('display_data', data={'image/png': base64.b64encode(buffer.getvalue()).decode(), 'text/plain': repr(figure)}, metadata={}))
        plt.close('all')

    original_display, original_show = IPython.display.display, plt.show
    IPython.display.display, plt.show = display, show
    count = 0
    try:
        for index, cell in enumerate(notebook.cells):
            if cell.cell_type != 'code':
                continue
            count += 1
            print(f'Executing analysis cell {index}', flush=True)
            outputs = []
            stdout, stderr = io.StringIO(), io.StringIO()
            cell.execution_count = count
            try:
                with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    exec(compile(cell.source, f'{path.name}:cell_{index}', 'exec'), namespace)
            except Exception as error:
                outputs.append(nbformat.v4.new_output('error', ename=type(error).__name__, evalue=str(error), traceback=traceback.format_exc().splitlines()))
                raise
            finally:
                for name, stream in [('stdout', stdout), ('stderr', stderr)]:
                    if stream.getvalue():
                        outputs.append(nbformat.v4.new_output('stream', name=name, text=stream.getvalue().replace(str(path.parent) + os.sep, '')))
                cell.outputs = outputs
                notebook.metadata['execution_engine'] = 'Python in-process; all code cells executed sequentially'
                nbformat.write(notebook, path)
        print('Executed all code cells; saved notebook outputs and figures.', flush=True)
    finally:
        IPython.display.display, plt.show = original_display, original_show


if __name__ == '__main__':
    execute(Path(__file__).resolve().parent.parent / 'Analysis.ipynb')
