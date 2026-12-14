#!/usr/bin/env python3
"""Builds the polykit repository: run from an empty directory, then `git -C repo fast-export --all > polykit.fast-export`."""
import os,subprocess,textwrap
R=os.path.abspath('repo'); os.makedirs(R,exist_ok=True)
def w(p,s):
    p=os.path.join(R,p); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(textwrap.dedent(s).lstrip('\n'))
n=[0]
def commit(msg,branch=None):
    n[0]+=1
    env=dict(os.environ,GIT_AUTHOR_NAME='Case Author',GIT_AUTHOR_EMAIL='case@example.invalid',GIT_COMMITTER_NAME='Case Author',GIT_COMMITTER_EMAIL='case@example.invalid',GIT_AUTHOR_DATE=f'2026-11-0{n[0]}T10:00:00Z' if n[0]<10 else f'2026-11-{n[0]}T10:00:00Z',GIT_COMMITTER_DATE=f'2026-11-0{n[0]}T10:00:00Z' if n[0]<10 else f'2026-11-{n[0]}T10:00:00Z')
    subprocess.run(['git','-C',R,'add','-A'],check=True)
    subprocess.run(['git','-C',R,'-c','commit.gpgSign=false','commit','-q','-m',msg],check=True,env=env)
def g(*a): return subprocess.run(['git','-C',R,*a],check=True,capture_output=True,text=True).stdout.strip()
subprocess.run(['git','init','-q','-b','main',R],check=True)
P='src/main/java/polykit/'; T='src/test/java/polykit/'
w('README.md','''
# polykit

A small model of Java expressions for checking lambdas against the type their context expects. `TargetTypes.of`
returns that type for an expression, and `Printer` prints binary expressions.
''')
w(P+'Type.java','''
package polykit;

/** A named type, such as {@code Function<String, String>}. */
public record Type(String name) {}
''')
w(P+'Method.java','''
package polykit;

import java.util.List;

/** A method's declared parameter types and return type. */
public record Method(String name, List<Type> paramTypes, Type returnType) {}
''')
w(P+'Node.java','''
package polykit;

/** A node of an expression tree. Each node records the node that contains it. */
public abstract class Node {
  private Node parent;

  /** Returns the node that contains this one, or null for a root. */
  public Node parent() {
    return parent;
  }

  /** Records {@code this} as the parent of {@code child} and returns the child. */
  protected final <N extends Node> N adopt(N child) {
    ((Node) child).parent = this;
    return child;
  }
}
''')
w(P+'Nodes.java','''
package polykit;

import java.util.List;

/** The kinds of node the model has. */
public final class Nodes {
  private Nodes() {}

  /** A lambda expression. */
  public static final class Lambda extends Node {}

  /** A local variable of a declared type. */
  public static final class Variable extends Node {
    private final Type type;

    public Variable(Type type) {
      this.type = type;
    }

    public Type type() {
      return type;
    }
  }

  /** {@code target = value}. */
  public static final class Assign extends Node {
    private final Variable target;
    private final Node value;

    public Assign(Variable target, Node value) {
      this.target = adopt(target);
      this.value = adopt(value);
    }

    public Variable target() {
      return target;
    }

    public Node value() {
      return value;
    }
  }

  /** A call of {@code method} with {@code args}. */
  public static final class Call extends Node {
    private final Method method;
    private final List<Node> args;

    public Call(Method method, List<Node> args) {
      this.method = method;
      this.args = List.copyOf(args);
      this.args.forEach(this::adopt);
    }

    public Method method() {
      return method;
    }

    public List<Node> args() {
      return args;
    }
  }

  /** {@code return value;} inside {@code method}. */
  public static final class Return extends Node {
    private final Method method;
    private final Node value;

    public Return(Method method, Node value) {
      this.method = method;
      this.value = adopt(value);
    }

    public Method method() {
      return method;
    }

    public Node value() {
      return value;
    }
  }

  /** {@code (inner)}. */
  public static final class Parens extends Node {
    private final Node inner;

    public Parens(Node inner) {
      this.inner = adopt(inner);
    }

    public Node inner() {
      return inner;
    }
  }

  /** {@code condition ? whenTrue : whenFalse}. */
  public static final class Conditional extends Node {
    private final Node condition;
    private final Node whenTrue;
    private final Node whenFalse;

    public Conditional(Node condition, Node whenTrue, Node whenFalse) {
      this.condition = adopt(condition);
      this.whenTrue = adopt(whenTrue);
      this.whenFalse = adopt(whenFalse);
    }

    public Node condition() {
      return condition;
    }
  }

  /** {@code left op right}. */
  public static final class Binary extends Node {
    private final BinaryOp op;
    private final Node left;
    private final Node right;

    public Binary(BinaryOp op, Node left, Node right) {
      this.op = op;
      this.left = adopt(left);
      this.right = adopt(right);
    }

    public BinaryOp op() {
      return op;
    }
  }
}
''')
w(P+'BinaryOp.java','''
package polykit;

/** The binary operators the model supports. */
public enum BinaryOp {
  ADD,
  SUB
}
''')
w(P+'Printer.java','''
package polykit;

/** Prints expressions as Java source. */
public final class Printer {
  private Printer() {}

  /** Returns the Java token of {@code op}. */
  public static String symbol(BinaryOp op) {
    return switch (op) {
      case ADD -> "+";
      case SUB -> "-";
    };
  }
}
''')
TT_HEAD='''
package polykit;

import polykit.Nodes.Assign;
import polykit.Nodes.Call;
import polykit.Nodes.Conditional;
import polykit.Nodes.Parens;
import polykit.Nodes.Return;

/** Finds the type a lambda's context expects, which the lambda is then checked against. */
public final class TargetTypes {
  private TargetTypes() {}

  /** Returns the type the context of {@code expr} expects, or null where the context gives no type. */
  public static Type of(Node expr) {
    Node parent = expr.parent();
    if (parent instanceof Assign assign && assign.value() == expr) {
      return assign.target().type();
    }
'''
TT_TAIL='''    return null;
  }
}
'''
cases=[]
def tt(): w(P+'TargetTypes.java',TT_HEAD+''.join(cases)+TT_TAIL)
tt()
TEST_HEAD='''
package polykit;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;
import polykit.Nodes.Assign;
import polykit.Nodes.Call;
import polykit.Nodes.Conditional;
import polykit.Nodes.Lambda;
import polykit.Nodes.Parens;
import polykit.Nodes.Return;
import polykit.Nodes.Variable;

class TargetTypesTest {
  static final Type FN = new Type("Function<String, String>");
  static final Method APPLY = new Method("apply", List.of(FN), FN);

  @Test
  void lambdaAssignedToAVariableGetsTheVariableType() {
    Lambda lambda = new Lambda();
    new Assign(new Variable(FN), lambda);
    assertEquals(FN, TargetTypes.of(lambda));
  }
'''
tests=[]
def ttest(): w(T+'TargetTypesTest.java',TEST_HEAD+''.join(tests)+'}\n')
ttest()
PT_HEAD='''
package polykit;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class PrinterTest {
  @Test
  void printsAddition() {
    assertEquals("+", Printer.symbol(BinaryOp.ADD));
  }

  @Test
  void printsSubtraction() {
    assertEquals("-", Printer.symbol(BinaryOp.SUB));
  }
'''
ptests=[]
def ptest(): w(T+'PrinterTest.java',PT_HEAD+''.join(ptests)+'}\n')
ptest()
commit('Add the expression model, TargetTypes for assignments, and Printer')
base=g('rev-parse','HEAD')
# target branch
g('checkout','-q','-b','target-types')
steps=[
('Find the target type of a lambda passed as a call argument\n\nFixes #11: `apply(s -> s)` was not checked against the parameter type.',
'''    if (parent instanceof Call call) {
      return call.method().paramTypes().get(call.args().indexOf(expr));
    }
''','''
  @Test
  void lambdaPassedAsAnArgumentGetsTheParameterType() {
    Lambda lambda = new Lambda();
    new Call(APPLY, List.of(lambda));
    assertEquals(FN, TargetTypes.of(lambda));
  }
'''),
('Find the target type of a returned lambda\n\nFixes #12: `return s -> s;` was not checked against the return type.',
'''    if (parent instanceof Return ret) {
      return ret.method().returnType();
    }
''','''
  @Test
  void returnedLambdaGetsTheReturnType() {
    Lambda lambda = new Lambda();
    new Return(APPLY, lambda);
    assertEquals(FN, TargetTypes.of(lambda));
  }
'''),
('Keep the target type of a parenthesized lambda\n\nFixes #14: `f = (s -> s);` lost its target type.',
'''    if (parent instanceof Parens parens && parens.parent() instanceof Assign assign) {
      return assign.target().type();
    }
''','''
  @Test
  void parenthesizedLambdaInAnAssignmentGetsTheVariableType() {
    Lambda lambda = new Lambda();
    new Assign(new Variable(FN), new Parens(lambda));
    assertEquals(FN, TargetTypes.of(lambda));
  }
'''),
('Find the target type of a lambda in a conditional\n\nFixes #15: `f = flag ? s -> s : s -> s + "!";` lost the target type of both branches.',
'''    if (parent instanceof Conditional cond && cond.condition() != expr && cond.parent() instanceof Assign assign) {
      return assign.target().type();
    }
''','''
  @Test
  void lambdaInAConditionalBranchGetsTheVariableType() {
    Lambda whenTrue = new Lambda();
    Lambda whenFalse = new Lambda();
    new Assign(new Variable(FN), new Conditional(new Variable(new Type("boolean")), whenTrue, whenFalse));
    assertEquals(FN, TargetTypes.of(whenTrue));
    assertEquals(FN, TargetTypes.of(whenFalse));
  }
'''),
]
for msg,c,t in steps:
    cases.append(c); tests.append(t); tt(); ttest(); commit(msg)
target_head=g('rev-parse','HEAD')
# control branch
g('checkout','-q',base,'-b','printer-ops')
ops=['ADD','SUB']
arms={'ADD':'"+"','SUB':'"-"'}
def bop(): w(P+'BinaryOp.java','''
package polykit;

/** The binary operators the model supports. */
public enum BinaryOp {
'''+',\n'.join('  '+o for o in ops)+'\n}\n')
def pr(): w(P+'Printer.java','''
package polykit;

/** Prints expressions as Java source. */
public final class Printer {
  private Printer() {}

  /** Returns the Java token of {@code op}. */
  public static String symbol(BinaryOp op) {
    return switch (op) {
'''+''.join(f'      case {o} -> {arms[o]};\n' for o in ops)+'''    };
  }
}
''')
for o,sym,word,iss in [('MUL','"*"','Multiplication',21),('DIV','"/"','Division',22),('MOD','"%"','Remainder',23)]:
    ops.append(o); arms[o]=sym; bop(); pr()
    ptests.append(f'''
  @Test
  void prints{word}() {{
    assertEquals({sym}, Printer.symbol(BinaryOp.{o}));
  }}
'''); ptest()
    commit(f'Add the {o} operator\n\nPart of #20: the model supports `*`, `/`, and `%`.')
control_head=g('rev-parse','HEAD')
g('checkout','-q','main')
print(base,target_head,control_head)
