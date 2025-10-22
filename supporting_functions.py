from gauss_method import GaussMethod


def print_matrix(matrix):
    for i in range(len(matrix)):
        for j in range(len(matrix[i])):
            print(matrix[i][j], sep=" ",end=" ")
        print()

def get_rang_matrix(matrix):
    print("до")

    copy_matrix = []
    for i in range(len(matrix)):
        array = []
        for j in range(len(matrix[i])):
            array.append(matrix[i][j])
        copy_matrix.append(array)
    print_matrix(copy_matrix)

    GaussMethod.implement_straight_stoke(copy_matrix)

    print("после")
    print_matrix(copy_matrix)

    rang = 0
    for i in range(len(copy_matrix)):
        is_only_zero_row = True
        for j in range(len(copy_matrix[i])):
            if copy_matrix[i][j] != 0:
                is_only_zero_row = False
                break
        if not is_only_zero_row:
            rang += 1

    print("Ранг", rang)
    return rang